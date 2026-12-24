<?php
// Zusammenspiel mit Rank Math: Keywords, Titel, Firmendaten, Inhaltsanalyse und strukturierte Daten
defined('ABSPATH') || exit;

/** Rank Math arbeitet erst, wenn sein Einrichtungsassistent abgeschlossen oder übersprungen ist */
function hc_rankmath(): bool {
    return defined('RANK_MATH_VERSION') && is_callable(['\\RankMath\\Helper', 'is_invalid_registration']) && !\RankMath\Helper::is_invalid_registration();
}

/** Trägt Keywords, Titel und Beschreibungen in leere Rank-Math-Felder ein. Eigene Eingaben bleiben */
function hc_rankmath_seiten(): int {
    $geaendert = 0;
    // auch Impressum und Datenschutz, die nicht zu hc_seiten() gehören
    foreach (get_posts(['post_type' => 'page', 'post_status' => ['publish', 'draft', 'private'], 'numberposts' => -1, 'meta_key' => 'hc_seo_titel']) as $s) {
        $neu = false;
        foreach (['focus_keyword' => 'keywords', 'title' => 'seo_titel', 'description' => 'seo_text'] as $rm => $hc) {
            $w = (string) get_post_meta($s->ID, "hc_$hc", true);
            if ($w === '' || (string) get_post_meta($s->ID, "rank_math_$rm", true) !== '') continue;
            update_post_meta($s->ID, "rank_math_$rm", wp_slash($w));
            $neu = true;
        }
        $geaendert += (int) $neu;
    }
    return $geaendert;
}

/** Firmendaten für Rank Math, nur solange dort noch niemand etwas eingestellt hat */
function hc_rankmath_firma(): bool {
    $o = get_option('rank-math-options-titles');
    if (!is_array($o) || !empty($o['phone']) || (($o['knowledgegraph_type'] ?? 'person') === 'company' && !empty($o['local_address']['streetAddress']))) return false;
    preg_match('/^(\d{5})\s+(.*)$/', hc('plzort'), $m);
    $logo = hc('bild_logo');
    update_option('rank-math-options-titles', array_merge($o, [
        'knowledgegraph_type' => 'company', 'knowledgegraph_name' => hc('firma'), 'website_name' => hc('firma'), 'knowledgegraph_logo' => hc_datei('bild_logo'), 'knowledgegraph_logo_id' => ctype_digit($logo) ? (int) $logo : 0,
        'local_business_type' => 'AutomotiveBusiness', 'url' => home_url('/'), 'email' => hc('email'), 'phone' => '+' . hc_nummer(hc('telefon')),
        'local_address' => ['streetAddress' => hc('strasse'), 'addressLocality' => $m[2] ?? hc('plzort'), 'addressRegion' => 'Rheinland-Pfalz', 'postalCode' => $m[1] ?? '', 'addressCountry' => 'DE'],
        'social_additional_profiles' => implode("\n", array_filter([hc('instagram'), hc('tiktok')])), 'open_graph_image' => hc_datei('bild_teilen'), '404_title' => 'Seite nicht gefunden %sep% %sitename%',
    ]));
    $module = (array) get_option('rank_math_modules', []);
    if (!in_array('local-seo', $module, true)) update_option('rank_math_modules', array_values(array_merge($module, ['local-seo'])));
    return true;
}

add_action('admin_post_hc_rankmath', function () {
    if (!current_user_can('manage_options')) wp_die('Keine Berechtigung.');
    check_admin_referer('hc_rankmath');
    if (!hc_rankmath()) wp_die('Rank Math ist noch nicht eingerichtet.');
    $firma = hc_rankmath_firma();
    set_transient('hc_rankmathbericht', [hc_rankmath_seiten(), $firma], 10 * MINUTE_IN_SECONDS);
    wp_safe_redirect(admin_url('admin.php?page=hc'));
    exit;
});

add_action('hc_hinweise', function () {
    if ($b = get_transient('hc_rankmathbericht')) {
        delete_transient('hc_rankmathbericht');
        echo '<div class="notice notice-success inline"><p>Rank Math: ' . (int) $b[0] . ' Seiten ausgefüllt. ' . ($b[1] ? 'Firmendaten eingetragen.' : 'Die vorhandenen Firmendaten blieben unverändert.') . '</p></div>';
    }
    if (!current_user_can('manage_options') || !get_option('hc_importiert')) return;
    if (!hc_rankmath()) {
        echo '<div class="notice notice-info inline"><p><strong>Rank Math ist noch nicht eingerichtet.</strong> Titel und Beschreibungen funktionieren auch ohne. Für die Punkte und Keywords: Plugins → Installieren → „Rank Math SEO“, danach den Einrichtungsassistenten abschließen oder überspringen.</p></div>';
        return;
    }
    if (!array_filter(hc_seiten(), fn($s) => get_post_meta($s->ID, 'hc_keywords', true) && !get_post_meta($s->ID, 'rank_math_focus_keyword', true))) return;
    echo '<div class="card"><h2>Keywords in Rank Math eintragen</h2><form method="post" action="' . esc_url(admin_url('admin-post.php')) . '"><input type="hidden" name="action" value="hc_rankmath">';
    wp_nonce_field('hc_rankmath');
    echo '<p>Füllt Keywords, Titel, Beschreibungen und Firmendaten aus, wo in Rank Math noch nichts steht.</p><p><button class="button button-primary">Eintragen</button></p></form></div>';
});

// Die Seiten haben kein WordPress-Textfeld: Rank Math bekommt den Inhalt für seine Analyse von hier
add_action('admin_enqueue_scripts', function ($haken) {
    $id = absint($_GET['post'] ?? 0);
    if ($haken !== 'post.php' || !hc_rankmath() || !hc_themeseite($id)) return;
    wp_enqueue_script('hc-rankmath', hc_theme('editor/rankmath.js'), ['wp-hooks'], null, false);
    wp_localize_script('hc-rankmath', 'hcRankMath', ['inhalt' => hc_inhalt(get_post($id), false)]);
});

// Strukturierte Daten: Rank Math liefert Firma und Seite, das Theme ergänzt Pfad, Leistung und Fragen
add_filter('rank_math/json_ld', function ($daten) {
    if (!is_page()) return $daten;
    $s = get_queried_object();
    if (!in_array(hc_typ($s->ID), ['seite', 'start'], true)) return $daten;
    $typen = fn($e) => is_array($e) ? (array) ($e['@type'] ?? []) : [];
    // Seiten sind keine Artikel eines Autors, außer jemand legt in Rank Math selbst ein Schema an
    if (!array_filter(array_keys((array) get_post_meta($s->ID)), fn($k) => str_starts_with($k, 'rank_math_schema_'))) {
        $daten = array_filter($daten, fn($e) => !array_intersect($typen($e), ['Article', 'BlogPosting', 'NewsArticle', 'Person']));
    }
    $vorhanden = array_merge([], ...array_values(array_map($typen, $daten)));
    foreach (hc_strukturdaten($s) as $e) {
        if (!in_array($e['@type'], ['WebPage', 'BreadcrumbList', 'Service', 'FAQPage'], true) || in_array($e['@type'], $vorhanden, true)) continue;
        // Verweise auf die Einträge von Rank Math umstellen
        $e = json_decode(str_replace([wp_json_encode(home_url('/#betrieb')), wp_json_encode(home_url('/#webseite'))], [wp_json_encode(home_url('/#organization')), wp_json_encode(home_url('/#website'))], wp_json_encode($e)), true);
        $daten['hc' . $e['@type']] = $e;
    }
    return $daten;
}, 99);

// Vorschaubild beim Teilen: das aus den Einstellungen, außer die Seite hat in Rank Math ein eigenes
foreach (['facebook', 'twitter'] as $netz) {
    add_action("rank_math/opengraph/$netz/add_images", function ($bild) use ($netz) {
        if (is_page() && !get_post_meta(get_queried_object_id(), "rank_math_{$netz}_image", true) && !get_post_meta(get_queried_object_id(), 'rank_math_facebook_image', true)) $bild->add_image(hc_datei('bild_teilen'));
    });
}
