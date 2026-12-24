<?php
// Holt die Beispielfotos und Filme aus dem Netz in die eigene Mediathek, ein Stück je Aufruf
defined('ABSPATH') || exit;

/** Was noch fremd eingebunden ist: Schlüssel => Adresse. Nur bekannte Quellen */
function hc_fremdmedien(): array {
    $liste = [];
    foreach (hc_seiten() as $s) {
        preg_match_all('~https://images\.pexels\.com/photos/(\d+)/([\w.-]+)~', $s->post_content, $m, PREG_SET_ORDER);
        foreach ($m as $x) $liste["px:$x[1]"] = "https://images.pexels.com/photos/$x[1]/$x[2]?auto=compress&cs=tinysrgb&w=2000";
    }
    foreach (hc_felder() as $k => $f) {
        $w = hc($k);
        if (in_array($f[2], ['bild', 'video'], true) && (str_starts_with($w, HC_PEXELS_FILM) || $w === hc_felder()['bild_logo'][3])) $liste["feld:$k"] = $w;
    }
    return $liste;
}

function hc_medium_holen(string $schluessel): string {
    $quelle = hc_fremdmedien()[$schluessel] ?? '';
    if ($quelle === '') return ''; // schon erledigt
    foreach (['file', 'media', 'image'] as $d) require_once ABSPATH . "wp-admin/includes/$d.php";
    $feld = str_starts_with($schluessel, 'feld:') ? substr($schluessel, 5) : '';
    // Schon in der Mediathek: das Logo auf der eigenen Domain oder ein früher abgebrochener Lauf
    $id = attachment_url_to_postid($quelle);
    if (!$id) $id = (int) (get_posts(['post_type' => 'attachment', 'post_status' => 'inherit', 'numberposts' => 1, 'fields' => 'ids', 'meta_key' => 'hc_herkunft', 'meta_value' => $quelle])[0] ?? 0);
    if (!$id) {
        $tmp = download_url($quelle, 120);
        if (is_wp_error($tmp)) return $tmp->get_error_message();
        $name = basename((string) wp_parse_url($quelle, PHP_URL_PATH));
        $id = media_handle_sideload(['name' => $name, 'tmp_name' => $tmp], 0);
        if (is_wp_error($id)) { @unlink($tmp); return $id->get_error_message(); }
        update_post_meta($id, 'hc_herkunft', wp_slash($quelle));
    }
    if ($feld !== '') {
        update_option('hc', [$feld => (string) $id] + (array) get_option('hc', []));
        return '';
    }
    foreach (hc_seiten() as $s) {
        [$html, $n] = hc_bild_ersetzen(hc_frisch($s->ID)->post_content, $schluessel, $id);
        if (!$n) continue;
        // Die Bildbeschreibung aus der Seite dient auch der Mediathek
        if (!get_post_meta($id, '_wp_attachment_image_alt', true) && preg_match('~<img\b(?=[^>]*wp-image-' . $id . '\b)[^>]*\salt="([^"]+)"~', $html, $a)) update_post_meta($id, '_wp_attachment_image_alt', wp_slash(html_entity_decode($a[1], ENT_QUOTES)));
        // Keine frühere Fassung anlegen: der Text ist unverändert
        $r = hc_ohne_kses(fn() => wp_update_post(wp_slash(['ID' => $s->ID, 'post_content' => $html]), true));
        if (is_wp_error($r)) return $r->get_error_message();
    }
    return '';
}

foreach (['hc_medien_liste' => fn() => ['liste' => array_keys(hc_fremdmedien())], 'hc_medium' => function () {
    if (function_exists('set_time_limit')) @set_time_limit(180);
    $fehler = hc_medium_holen(sanitize_text_field(wp_unslash($_POST['schluessel'] ?? '')));
    return ['ok' => $fehler === '', 'grund' => $fehler];
}] as $aktion => $tun) {
    add_action("wp_ajax_$aktion", function () use ($tun) {
        check_ajax_referer('hc_schritt', 'nonce');
        if (!current_user_can('manage_options')) wp_send_json(['ok' => false, 'grund' => 'Keine Berechtigung.'], 403);
        wp_send_json($tun() + ['ok' => true]);
    });
}

add_action('hc_hinweise', function () {
    if (!get_option('hc_importiert') || !current_user_can('manage_options')) return;
    $n = count(hc_fremdmedien());
    if (!$n) return;
    echo '<div class="card"><h2>Schritt 2: Beispielbilder und Filme in die Mediathek holen</h2><p>' . (int) $n . ' Dateien (Pexels und Logo) kommen noch von fremden Servern. Holen Sie sie vor der Veröffentlichung in die eigene Mediathek, zusammen rund 51 MB. Lassen Sie dieses Fenster offen, bis der Balken voll ist.</p><p><button type="button" class="button button-primary" data-hc-holen>Jetzt holen</button></p><progress style="width:100%" value="0" max="' . (int) $n . '" hidden></progress><p data-hc-stand role="status"></p></div>';
});
