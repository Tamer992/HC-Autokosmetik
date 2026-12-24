<?php
defined('ABSPATH') || exit;
$start = is_front_page() && !hc_bearbeiten(); ?><!doctype html>
<html <?php language_attributes(); ?>>
<head>
<meta charset="<?php bloginfo('charset'); ?>">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<?php wp_head();
if ($start) : ?>
<script>if (!matchMedia('(prefers-reduced-motion: reduce)').matches) { document.documentElement.classList.add('laedt'); setTimeout(() => { document.documentElement.classList.remove('laedt'); document.querySelector('.lader')?.remove(); }, 4000); }</script>
<?php endif; ?>
</head>
<body class="<?php echo esc_attr(hc_koerperklasse()); ?>">
<?php wp_body_open();
if ($start) : ?>
<div class="lader" aria-hidden="true"><div class="lader-rad">
  <div class="bahn"><i></i><i></i><b></b></div>
  <div class="glanz"><div class="schwung"><img class="lauf" src="<?php echo esc_url(hc_datei('bild_lader')); ?>" width="640" height="640" alt="" fetchpriority="high"></div></div>
  <div class="nabe"><img src="<?php echo esc_url(hc_datei('bild_nabe')); ?>" width="192" height="100" alt="" fetchpriority="high"></div>
</div></div>
<?php endif; ?>
<a class="sprung" href="#inhalt">Zum Inhalt</a>
<?php echo hc_kopf();
