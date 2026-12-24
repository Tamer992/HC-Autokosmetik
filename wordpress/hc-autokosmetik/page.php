<?php
defined('ABSPATH') || exit;
$s = get_queried_object();
if (hc_typ($s->ID) === 'baustein') { // Formular, Bewertungen und Fuß werden ohne Seite drumherum bearbeitet
    if (!current_user_can('edit_post', $s->ID)) { wp_safe_redirect(home_url('/')); exit; } ?><!doctype html>
<html <?php language_attributes(); ?>>
<head><meta charset="<?php bloginfo('charset'); ?>"><meta name="viewport" content="width=device-width, initial-scale=1"><?php wp_head(); ?></head>
<body class="<?php echo esc_attr(hc_koerperklasse() . ' hc-einzelteil'); ?>">
<main id="inhalt" data-hc-inhalt><?php echo hc_inhalt($s); ?></main>
<?php wp_footer(); ?></body></html>
<?php
    return;
}
get_header();
if (hc_themeseite($s->ID) && !post_password_required()) {
    printf('<main id="inhalt" data-hc-inhalt data-leistung="%s" data-anliegen="%s">%s</main>', esc_attr(hc_meta('vorwahl')), esc_attr(hc_meta('anliegen')), hc_inhalt($s));
} else { // Impressum, Datenschutz und selbst angelegte Seiten: normaler WordPress-Editor
    the_post();
    echo '<main id="inhalt">' . hc_textseite(get_the_title(), apply_filters('the_content', get_the_content())) . '</main>';
}
get_footer();
