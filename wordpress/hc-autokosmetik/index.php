<?php
defined('ABSPATH') || exit;
get_header();
$text = '';
while (have_posts()) {
    the_post();
    $text .= is_singular() ? apply_filters('the_content', get_the_content())
        : '<h2><a href="' . esc_url(get_permalink()) . '">' . esc_html(get_the_title()) . '</a></h2><p>' . esc_html(get_the_excerpt()) . '</p>';
}
echo '<main id="inhalt">' . hc_textseite(is_singular() ? get_the_title() : (is_search() ? 'Suche' : 'Beiträge'), $text) . '</main>';
get_footer();
