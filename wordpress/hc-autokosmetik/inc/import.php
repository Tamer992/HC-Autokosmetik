<?php
// Legt Seiten, eigene Bilder und das Menü an. Ein zweiter Lauf ergänzt nur, was fehlt
defined('ABSPATH') || exit;

/** Bild aus dem Theme einmalig in die Mediathek legen; Rückgabe: Nummer oder 0 */
function hc_bild_anlegen(string $name, string $alt): int {
    $da = get_posts(['post_type' => 'attachment', 'post_status' => 'inherit', 'numberposts' => 1, 'fields' => 'ids', 'meta_key' => 'hc_bild', 'meta_value' => $name]);
    if ($da) return (int) $da[0];
    $quelle = get_template_directory() . '/bilder/' . basename($name);
    if (!is_readable($quelle)) return 0;
    $ziel = wp_upload_bits(basename($name), null, (string) file_get_contents($quelle));
    if (!empty($ziel['error'])) return 0;
    require_once ABSPATH . 'wp-admin/includes/image.php';
    $id = wp_insert_attachment(['post_title' => pathinfo($name, PATHINFO_FILENAME), 'post_mime_type' => wp_check_filetype($ziel['file'])['type'], 'post_status' => 'inherit'], $ziel['file'], 0, true);
    if (is_wp_error($id)) return 0;
    wp_update_attachment_metadata($id, wp_generate_attachment_metadata($id, $ziel['file']));
    update_post_meta($id, 'hc_bild', $name);
    if ($alt !== '') update_post_meta($id, '_wp_attachment_image_alt', wp_slash($alt));
    return $id;
}

function hc_menue_anlegen(array $punkte, array $ids): bool {
    if (wp_get_nav_menu_object(get_nav_menu_locations()['haupt'] ?? 0)) return true; // eine gelöschte Zuordnung zählt nicht
    $menue = wp_create_nav_menu('HC Hauptmenü');
    if (is_wp_error($menue)) return false;
    $anlegen = function (array $liste, int $eltern) use (&$anlegen, $menue, $ids) {
        foreach ($liste as $p) {
            $ziel = $ids[$p['quelle'] ?? ''] ?? 0;
            $id = wp_update_nav_menu_item($menue, 0, wp_slash(['menu-item-title' => $p['name'], 'menu-item-parent-id' => $eltern, 'menu-item-status' => 'publish', 'menu-item-classes' => $p['klasse'] ?? '']
                + ($ziel ? ['menu-item-type' => 'post_type', 'menu-item-object' => 'page', 'menu-item-object-id' => $ziel] : ['menu-item-type' => 'custom', 'menu-item-url' => '#'])));
            if (!is_wp_error($id)) $anlegen($p['kinder'] ?? [], $id);
        }
    };
    $anlegen($punkte, 0);
    set_theme_mod('nav_menu_locations', ['haupt' => $menue] + get_nav_menu_locations());
    return true;
}

function hc_importieren(): array {
    if (function_exists('set_time_limit')) @set_time_limit(0);
    $m = hc_json('seiten');
    $b = ['neu' => 0, 'vorhanden' => 0, 'probleme' => []];
    if (empty($m['seiten'])) return ['probleme' => ['Die Inhaltsdatei im Theme fehlt.']] + $b;
    if (!get_option('permalink_structure')) $GLOBALS['wp_rewrite']->set_permalink_structure('/%postname%/');

    $ersatz = ['%%home%%' => untrailingslashit(home_url())];
    foreach ($m['bilder'] as $name => $alt) {
        $id = hc_bild_anlegen($name, $alt);
        if (!$id) { $b['probleme'][] = "Bild fehlt: $name"; continue; }
        $ersatz["%%bild:$name%%"] = wp_get_attachment_url($id);
        $ersatz["%%id:$name%%"] = "wp-image-$id";
    }
    if ($b['probleme']) return $b; // Seiten erst anlegen, wenn alle Bilder da sind

    $ids = [];
    foreach ($m['seiten'] as $s) {
        $q = $s['quelle'];
        $da = get_posts(['post_type' => 'page', 'post_status' => ['publish', 'draft', 'private', 'pending', 'future', 'trash'], 'numberposts' => 1, 'fields' => 'ids', 'meta_key' => 'hc_quelle', 'meta_value' => $q]);
        if ($da) { $ids[$q] = (int) $da[0]; $b['vorhanden']++; continue; }
        $pfad = ($s['eltern'] ? $s['eltern'] . '/' : '') . $s['slug'];
        $fremd = get_page_by_path($pfad);
        if ($fremd && $s['typ'] === '') { // eigenes Impressum oder eigener Datenschutz bleibt stehen
            $ids[$q] = $fremd->ID;
            update_post_meta($fremd->ID, 'hc_quelle', $q);
            $b['vorhanden']++;
            continue;
        }
        if ($fremd) {
            $b['probleme'][] = "Unter /$pfad/ gibt es schon die Seite „{$fremd->post_title}“. Ändern Sie deren Adresse oder legen Sie sie in den Papierkorb und leeren ihn. Dann hier noch einmal klicken.";
            continue;
        }
        if ($s['eltern'] && empty($ids[$s['eltern']])) { $b['probleme'][] = "/$pfad/ wartet auf die Seite /{$s['eltern']}/."; continue; }
        $id = hc_ohne_kses(fn() => wp_insert_post(wp_slash([
            'post_type' => 'page', 'post_status' => in_array($s['typ'], ['fehler', 'baustein'], true) ? 'private' : 'publish', 'post_title' => $s['titel'], 'post_name' => $s['slug'],
            'post_parent' => $s['eltern'] ? $ids[$s['eltern']] : 0, 'menu_order' => $s['reihe'], 'comment_status' => 'closed', 'ping_status' => 'closed',
            'post_content' => strtr((string) file_get_contents(get_template_directory() . '/inhalt/' . basename($s['datei'])), $ersatz),
        ]), true));
        if (is_wp_error($id)) { $b['probleme'][] = "/$pfad/: " . $id->get_error_message(); continue; }
        foreach (['quelle', 'typ', 'vorwahl', 'anliegen', 'dienst', 'dienstart', 'ort', 'seo_titel', 'seo_text', 'keywords'] as $k) {
            if (($s[$k] ?? '') !== '') update_post_meta($id, "hc_$k", wp_slash($s[$k]));
        }
        $ids[$q] = $id;
        $b['neu']++;
    }
    if (!empty($ids['start'])) {
        update_option('show_on_front', 'page');
        update_option('page_on_front', $ids['start']);
    }
    if (!empty($ids['datenschutz']) && !get_option('hc_importiert')) update_option('wp_page_for_privacy_policy', $ids['datenschutz']);
    if (!$b['probleme'] && !hc_menue_anlegen($m['menue'], $ids)) $b['probleme'][] = 'Das Menü ließ sich nicht anlegen.';
    flush_rewrite_rules();
    if (!$b['probleme']) {
        update_option('hc_importiert', 1);
        if (hc_rankmath()) { hc_rankmath_firma(); hc_rankmath_seiten(); }
    }
    return $b;
}

add_action('admin_post_hc_import', function () {
    if (!current_user_can('manage_options')) wp_die('Keine Berechtigung.');
    check_admin_referer('hc_import');
    set_transient('hc_bericht', hc_importieren(), 10 * MINUTE_IN_SECONDS);
    wp_safe_redirect(admin_url('admin.php?page=hc'));
    exit;
});

add_action('hc_hinweise', function () {
    if ($b = get_transient('hc_bericht')) {
        delete_transient('hc_bericht');
        echo '<div class="notice notice-' . ($b['probleme'] ? 'warning' : 'success') . ' inline"><p>' . (int) $b['neu'] . ' Seiten angelegt, ' . (int) $b['vorhanden'] . ' waren schon vorhanden.</p>';
        foreach ($b['probleme'] as $p) echo '<p>' . esc_html($p) . '</p>';
        echo '</div>';
    }
    if (get_option('hc_importiert') || !current_user_can('manage_options')) return;
    echo '<div class="card"><h2>Schritt 1: Inhalte anlegen</h2><form method="post" action="' . esc_url(admin_url('admin-post.php')) . '"><input type="hidden" name="action" value="hc_import">';
    wp_nonce_field('hc_import');
    echo '<p>Legt alle Seiten, das Menü und die eigenen Bilder an und setzt die Startseite. Vorhandene Seiten bleiben unverändert. Das dauert bis zu zwei Minuten.</p><p><button class="button button-primary">Inhalte jetzt anlegen</button></p></form></div>';
});
add_action('admin_notices', function () {
    $s = get_current_screen();
    if (get_option('hc_importiert') || !current_user_can('manage_options') || !$s || !in_array($s->id, ['dashboard', 'themes'], true)) return;
    echo '<div class="notice notice-info"><p><strong>HC-Autokosmetik:</strong> Die Inhalte fehlen noch. <a href="' . esc_url(admin_url('admin.php?page=hc')) . '">Zur Einrichtung</a></p></div>';
});
