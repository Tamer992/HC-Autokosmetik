<?php
// Tempo (Cache und Kompression) und Schutz der Benutzernamen
defined('ABSPATH') || exit;

/** Regeln für die .htaccess. HTML bleibt ohne Cache, CSS und JavaScript tragen eine Versionsnummer in der Adresse */
function hc_htaccess_regeln(): array {
    return explode("\n", <<<'REGELN'
<IfModule mod_mime.c>
AddType font/woff2 .woff2
AddType image/webp .webp
</IfModule>
<IfModule mod_deflate.c>
<IfModule mod_filter.c>
AddOutputFilterByType DEFLATE text/css text/javascript application/javascript application/json image/svg+xml text/plain application/xml
</IfModule>
</IfModule>
<IfModule mod_expires.c>
ExpiresActive On
ExpiresByType text/css "access plus 1 year"
ExpiresByType text/javascript "access plus 1 year"
ExpiresByType application/javascript "access plus 1 year"
ExpiresByType font/woff2 "access plus 1 year"
ExpiresByType image/webp "access plus 1 month"
ExpiresByType image/jpeg "access plus 1 month"
ExpiresByType image/png "access plus 1 month"
ExpiresByType image/svg+xml "access plus 1 month"
ExpiresByType video/mp4 "access plus 1 month"
</IfModule>
REGELN);
}

/** Schreibt den Block in die .htaccess. Antwortet der Server danach mit einem Fehler, fliegt er wieder raus */
function hc_htaccess_setzen(): string {
    require_once ABSPATH . 'wp-admin/includes/file.php';
    require_once ABSPATH . 'wp-admin/includes/misc.php';
    $datei = get_home_path() . '.htaccess';
    if (!insert_with_markers($datei, 'HC-Autokosmetik', hc_htaccess_regeln())) return 'Die Datei .htaccess ist nicht beschreibbar.';
    $code = (int) wp_remote_retrieve_response_code(wp_remote_get(get_template_directory_uri() . '/style.css?pruefung=' . time(), ['timeout' => 10, 'sslverify' => false]));
    if ($code === 200) return '';
    insert_with_markers($datei, 'HC-Autokosmetik', []);
    return 'Der Testabruf danach scheiterte (' . ($code ?: 'keine Antwort') . '), die Regeln wurden wieder entfernt.';
}

// Einmal je Theme-Version, beim ersten Aufruf der Verwaltung
add_action('admin_init', function () {
    $version = (string) wp_get_theme()->get('Version');
    if (wp_doing_ajax() || !current_user_can('manage_options') || get_option('hc_technik') === $version) return;
    update_option('hc_technik', $version);
    update_option('hc_technikfehler', hc_htaccess_setzen());
});
add_action('hc_hinweise', function () {
    $fehler = (string) get_option('hc_technikfehler');
    if ($fehler !== '' && current_user_can('manage_options')) echo '<div class="notice notice-warning inline"><p><strong>Cache und Kompression sind nicht aktiv.</strong> ' . esc_html($fehler) . '</p></div>';
});

// Benutzernamen sind für Besucher nicht abrufbar. Angemeldete behalten die Schnittstelle für den Editor
add_filter('rest_endpoints', fn($ziele) => is_user_logged_in() ? $ziele : array_filter($ziele, fn($p) => !str_starts_with($p, '/wp/v2/users'), ARRAY_FILTER_USE_KEY));
add_filter('oembed_response_data', fn($d) => array_diff_key($d, ['author_name' => 1, 'author_url' => 1]));
add_filter('wp_sitemaps_add_provider', fn($anbieter, $name) => $name === 'users' ? false : $anbieter, 10, 2);
// Autorenseiten verraten Anmeldenamen und werden hier nicht gebraucht
add_action('template_redirect', function () { if (is_author() || isset($_GET['author'])) { wp_safe_redirect(home_url('/'), 301); exit; } }, 0);
