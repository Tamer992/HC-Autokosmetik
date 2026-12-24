<?php
// Titel, Beschreibung, Vorschaubild und strukturierte Daten
defined('ABSPATH') || exit;

/** Ist ein SEO-Plugin aktiv, übernimmt es Titel, Beschreibung und Vorschaubild */
function hc_seo_plugin(): bool { return hc_rankmath() || defined('WPSEO_VERSION'); }

add_filter('pre_get_document_title', fn($t) => hc_seo_plugin() || hc_meta('seo_titel') === '' ? $t : hc_meta('seo_titel'), 20);

add_action('wp_head', function () {
    $u = get_template_directory_uri();
    echo '<meta name="theme-color" content="#0d0e10">' . "\n";
    if (!has_site_icon()) echo '<link rel="icon" href="' . esc_url("$u/bilder/zeichen-96.png") . '" sizes="96x96" type="image/png">' . "\n" . '<link rel="apple-touch-icon" href="' . esc_url("$u/bilder/zeichen-180.png") . '">' . "\n";
    foreach (['700', '400'] as $f) echo '<link rel="preload" href="' . esc_url("$u/schrift/lato-latin-$f-normal.woff2") . '" as="font" type="font/woff2" crossorigin>' . "\n";
    if (!is_page() || post_password_required()) return;
    $s = get_queried_object();
    if (!hc_seo_plugin()) {
        $text = hc_meta('seo_text');
        $og = ['type' => 'website', 'locale' => 'de_DE', 'site_name' => hc('firma'), 'title' => wp_get_document_title(), 'description' => $text, 'url' => get_permalink($s), 'image' => hc_datei('bild_teilen')];
        if ($text !== '') echo '<meta name="description" content="' . esc_attr($text) . '">' . "\n";
        foreach (array_filter($og) as $k => $w) echo '<meta property="og:' . $k . '" content="' . esc_attr($w) . '">' . "\n";
        echo '<meta name="twitter:card" content="summary_large_image">' . "\n";
    }
    if (hc_rankmath() || !in_array(hc_typ($s->ID), ['seite', 'start'], true)) return;
    echo '<script type="application/ld+json">' . wp_json_encode(['@context' => 'https://schema.org', '@graph' => hc_strukturdaten($s)], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG) . "</script>\n";
}, 2);

function hc_staedte(string $liste): array {
    return array_map(fn($o) => ['@type' => 'City', 'name' => $o], array_values(array_filter(array_map('trim', explode("\n", $liste)))));
}
function hc_nurtext(string $html): string {
    return trim(preg_replace('/\s+/u', ' ', html_entity_decode(wp_strip_all_tags($html), ENT_QUOTES | ENT_HTML5, 'UTF-8')));
}

/** Strukturierte Daten aus dem aktuellen Stand der Seite, damit sie Änderungen folgen */
function hc_strukturdaten(WP_Post $s): array {
    $start = home_url('/');
    $u = get_permalink($s);
    $betrieb = ['@id' => "{$start}#betrieb"];
    $m = fn($k) => (string) get_post_meta($s->ID, "hc_$k", true);
    preg_match('/^(\d{5})\s+(.*)$/', hc('plzort'), $plz);
    $titel = $m('seo_titel') ?: get_the_title($s);
    $dienst = $m('dienst');
    $inhalt = hc_inhalt($s, false);
    $graph = [
        array_filter(['@type' => 'AutomotiveBusiness', '@id' => $betrieb['@id'], 'name' => hc('firma'), 'url' => $start, 'telephone' => '+' . hc_nummer(hc('telefon')), 'email' => hc('email'),
            'image' => hc_datei('bild_teilen'), 'logo' => hc_datei('bild_logo'), 'description' => hc('kurztext'),
            'address' => ['@type' => 'PostalAddress', 'streetAddress' => hc('strasse'), 'postalCode' => $plz[1] ?? '', 'addressLocality' => $plz[2] ?? hc('plzort'), 'addressRegion' => 'Rheinland-Pfalz', 'addressCountry' => 'DE'],
            'hasMap' => hc('google'), 'areaServed' => hc_staedte(hc('orte')), 'sameAs' => array_values(array_filter([hc('instagram'), hc('tiktok')]))]),
        ['@type' => 'WebSite', '@id' => "{$start}#webseite", 'url' => $start, 'name' => hc('firma'), 'inLanguage' => 'de-DE', 'publisher' => $betrieb],
        array_filter(['@type' => 'WebPage', '@id' => "$u#seite", 'url' => $u, 'name' => $titel, 'description' => $m('seo_text'), 'inLanguage' => 'de-DE', 'isPartOf' => ['@id' => "{$start}#webseite"],
            'about' => $dienst !== '' ? ['@id' => "$u#leistung"] : $betrieb, 'breadcrumb' => str_contains($inhalt, 'class="krumen"') ? ['@id' => "$u#pfad"] : null]),
    ];
    if (preg_match('~<nav\b[^>]*class="krumen".*?</nav>~s', $inhalt, $nav) && preg_match_all('~<li[^>]*>(?:<a\b[^>]*href="([^"]+)"[^>]*>)?(.*?)</li>~s', $nav[0], $k, PREG_SET_ORDER)) {
        $graph[] = ['@type' => 'BreadcrumbList', '@id' => "$u#pfad", 'itemListElement' => array_map(fn($x, $i) => ['@type' => 'ListItem', 'position' => $i + 1, 'name' => hc_nurtext($x[2]), 'item' => $x[1] ? html_entity_decode($x[1]) : $u], $k, array_keys($k))];
    }
    if ($dienst !== '') {
        $graph[] = array_filter(['@type' => 'Service', '@id' => "$u#leistung", 'name' => $dienst, 'serviceType' => $m('dienstart') ?: $dienst, 'description' => $m('seo_text'), 'url' => $u,
            'provider' => $betrieb, 'areaServed' => hc_staedte($m('ort') ?: hc('orte'))]);
    }
    if (preg_match('~<section\b(?![^>]*\shidden)[^>]*class="fragen\b.*?</section>~s', $inhalt, $f)
        && preg_match_all('~<details(?![^>]*\shidden)[^>]*>\s*<summary[^>]*>(.*?)</summary>(.*?)</details>~s', $f[0], $x, PREG_SET_ORDER)) {
        $graph[] = ['@type' => 'FAQPage', '@id' => "$u#fragen", 'mainEntity' => array_map(fn($q) => ['@type' => 'Question', 'name' => hc_nurtext($q[1]), 'acceptedAnswer' => ['@type' => 'Answer', 'text' => hc_nurtext($q[2])]], $x)];
    }
    return $graph;
}

// Felder im WordPress-Fenster „Seite bearbeiten“
const HC_SEITENFELDER = [
    'seo_titel' => ['Titel bei Google', 'Höchstens 60 Zeichen.'], 'seo_text' => ['Beschreibung bei Google', 'Höchstens 160 Zeichen.'],
    'vorwahl' => ['Vorausgewählte Leistung im Formular', 'Wäsche, Innenraum, Lack, Versiegelung, Dellen und Kratzer, Leder, Scheiben, Ganzes Auto, Felgen, Veredelung, Teile oder Beratung.'],
    'anliegen' => ['Text nach „Anfrage zu:“ im Nachrichtenfeld', 'Leer lassen, dann bleibt das Feld leer.'],
    'dienst' => ['Name der Leistung für Google', ''], 'ort' => ['Ort der Leistung für Google', 'Leer bedeutet: das ganze Einzugsgebiet.'],
];
add_action('add_meta_boxes_page', function ($seite) {
    if (!in_array(hc_typ($seite->ID), ['seite', 'start'], true)) return;
    add_meta_box('hc-angaben', 'HC-Autokosmetik: Suchmaschinen und Formular', function ($s) {
        wp_nonce_field('hc_angaben', 'hc_angaben_nonce');
        foreach (HC_SEITENFELDER as $k => [$titel, $hilfe]) {
            if (hc_seo_plugin() && str_starts_with($k, 'seo_')) continue;
            echo '<p><label for="hc_' . $k . '"><strong>' . esc_html($titel) . '</strong></label><br><input type="text" class="widefat" id="hc_' . $k . '" name="hc_' . $k . '" value="' . esc_attr((string) get_post_meta($s->ID, "hc_$k", true)) . '"><span class="description">' . esc_html($hilfe) . '</span></p>';
        }
    }, 'page', 'normal', 'high');
});
add_action('save_post_page', function ($id) {
    if (!isset($_POST['hc_angaben_nonce']) || !wp_verify_nonce(sanitize_key($_POST['hc_angaben_nonce']), 'hc_angaben') || !current_user_can('edit_post', $id)) return;
    foreach (array_keys(HC_SEITENFELDER) as $k) if (isset($_POST["hc_$k"])) update_post_meta($id, "hc_$k", sanitize_text_field($_POST["hc_$k"]));
});

// llms.txt für KI-Dienste, aus den veröffentlichten Seiten erzeugt
add_action('template_redirect', function () {
    $pfad = (string) wp_parse_url($_SERVER['REQUEST_URI'] ?? '', PHP_URL_PATH);
    if ($pfad !== (string) wp_parse_url(home_url('/llms.txt'), PHP_URL_PATH) || !get_option('blog_public')) return;
    if (hc_rankmath() && in_array('llms-txt', (array) get_option('rank_math_modules', []), true)) return;
    status_header(200);
    header('Content-Type: text/plain; charset=utf-8');
    echo '# ' . hc('firma') . "\n\n> " . hc('kurztext') . "\n\n" . hc('strasse') . ', ' . hc('plzort') . "\nTelefon: " . hc('telefon') . "\nE-Mail: " . hc('email') . "\n\n## Seiten\n\n";
    foreach (hc_seiten() as $s) {
        if ($s->post_status !== 'publish') continue;
        $text = (string) (get_post_meta($s->ID, 'rank_math_description', true) ?: get_post_meta($s->ID, 'hc_seo_text', true));
        echo '- [' . wp_specialchars_decode(get_the_title($s)) . '](' . get_permalink($s) . ')' . ($text !== '' ? ": $text" : '') . "\n";
    }
    exit;
}, 0);
