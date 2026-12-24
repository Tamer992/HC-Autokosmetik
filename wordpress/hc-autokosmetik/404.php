<?php
defined('ABSPATH') || exit;
get_header();
$s = hc_seite('404');
echo '<main id="inhalt" data-leistung="" data-anliegen="">' . ($s ? hc_inhalt($s, false) : hc_textseite('Diese Seite gibt es nicht', '<p><a href="' . esc_url(home_url('/')) . '">Zur Startseite</a></p>')) . '</main>';
get_footer();
