<?php
defined('ABSPATH') || exit;

foreach (['einstellungen', 'menue', 'ausgabe', 'formular', 'seo', 'editor', 'import', 'medien', 'rankmath', 'technik'] as $teil) {
    require __DIR__ . "/inc/$teil.php";
}

add_action('after_setup_theme', function () {
    add_theme_support('title-tag');
    add_theme_support('post-thumbnails');
    add_theme_support('html5', ['style', 'script']);
    register_nav_menus(['haupt' => 'Hauptmenü (PC und Handy)']);
});

/** Adresse einer Theme-Datei mit Änderungszeit, damit Besucher nach einem Update den neuen Stand sehen */
function hc_theme(string $datei): string {
    return get_template_directory_uri() . "/$datei?v=" . filemtime(get_template_directory() . "/$datei");
}

add_action('wp_enqueue_scripts', function () {
    wp_enqueue_style('hc', hc_theme('css/stil.css'), [], null);
    wp_enqueue_style('hc-wp', hc_theme('css/wp.css'), ['hc'], null);
    if (hc_bearbeiten()) return; // beim Bearbeiten läuft kein Seitenskript, alles bleibt sichtbar
    wp_enqueue_script('hc', hc_theme('js/seite.js'), [], null, ['strategy' => 'defer']);
    wp_add_inline_script('hc', 'window.hcSeite=' . wp_json_encode([
        'ajax' => admin_url('admin-ajax.php'),
        'film' => hc_film(),
        'texte' => array_combine(['name', 'kontakt', 'leistung', 'danke', 'danach', 'sendet', 'senden'], array_map('hc', ['f_name', 'f_kontakt', 'f_leistung', 'f_danke', 'f_danach', 'f_sendet', 'f_senden'])),
    ], JSON_HEX_TAG | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES), 'before');
});

// Die Seiten bringen ihre Gestaltung selbst mit, die Standardstile der Blöcke stören nur
add_action('wp_enqueue_scripts', function () {
    if (!is_page() || !hc_themeseite(get_queried_object_id())) return;
    foreach (['wp-block-library', 'wp-block-library-theme', 'global-styles', 'classic-theme-styles'] as $h) wp_dequeue_style($h);
}, 100);
remove_action('wp_head', 'print_emoji_detection_script', 7);
remove_action('wp_print_styles', 'print_emoji_styles');
add_action('init', fn() => remove_action('wp_enqueue_scripts', 'wp_enqueue_emoji_styles'));
// sizes="auto" gibt nachgeladenen Bildern eine Ersatzgröße und verzerrt sie
add_filter('wp_img_tag_add_auto_sizes', '__return_false');
