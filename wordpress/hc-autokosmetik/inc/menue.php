<?php
// Kopfzeile, Menü am PC und am Handy. Beide Menüs kommen aus Design → Menüs
defined('ABSPATH') || exit;

/** Menüpunkte nach Eltern-Nummer */
function hc_menuepunkte(): array {
    $orte = get_nav_menu_locations();
    $punkte = !empty($orte['haupt']) ? wp_get_nav_menu_items($orte['haupt']) : [];
    $baum = [];
    foreach ($punkte ?: [] as $p) $baum[(int) $p->menu_item_parent][] = $p;
    return $baum;
}

function hc_menuelink($p, string $mehr = ''): string {
    return '<a href="' . esc_url($p->url) . '"' . ($p->target ? ' target="' . esc_attr($p->target) . '" rel="noopener"' : '') . $mehr . '>' . esc_html(wp_specialchars_decode($p->title, ENT_QUOTES)) . '</a>';
}

/** Aufgeklapptes Feld. Punkte mit eigenen Unterpunkten sind Gruppen, die CSS-Klasse „neue-spalte“ beginnt eine Spalte */
function hc_klappfeld(array $kinder, array $baum): string {
    $liste = fn($l) => '<ul>' . implode('', array_map(fn($x) => '<li>' . hc_menuelink($x) . '</li>', $l)) . '</ul>';
    if (!array_filter($kinder, fn($k) => isset($baum[$k->ID]))) return '<div class="klapp">' . $liste($kinder) . '</div>';
    $h = '';
    foreach ($kinder as $i => $k) {
        if ($i === 0 || in_array('neue-spalte', (array) $k->classes, true)) $h .= ($i ? '</div>' : '') . '<div>';
        $h .= isset($baum[$k->ID]) ? '<b>' . esc_html($k->title) . '</b>' . $liste($baum[$k->ID]) : $liste([$k]);
    }
    return '<div class="klapp breit">' . $h . '</div></div>';
}

function hc_netz(): string {
    $h = '';
    foreach (['wa' => ['WhatsApp', '#hc-wa'], 'insta' => ['Instagram', '#hc-insta'], 'tiktok' => ['TikTok', '#hc-tiktok']] as $k => [$name, $ziel]) {
        $u = hc_linkziele()[$ziel];
        if ($u !== '' && $u !== 'https://wa.me/') $h .= '<a href="' . esc_url($u) . '" target="_blank" rel="noopener" aria-label="' . $name . '">' . hc_symbol($k) . '</a>';
    }
    return '<div class="netz">' . $h . '</div>';
}

function hc_logo(string $alt): string {
    $id = hc('bild_logo');
    [, $b, $h] = ctype_digit($id) ? (wp_get_attachment_image_src((int) $id, 'full') ?: [0, 2560, 333]) : [0, 2560, 333];
    return '<img src="' . esc_url(hc_datei('bild_logo')) . '" width="' . (int) $b . '" height="' . (int) $h . '" alt="' . esc_attr($alt) . '">';
}

/** Zum Formular dieser Seite, sonst zur Kontaktseite */
function hc_anfrageziel(): string {
    $s = is_page() ? get_queried_object() : null;
    return $s && str_contains($s->post_content, '[hc_formular') ? '#kontakt' : hc_adresse('kontakt') . '#kontakt';
}

function hc_kopf(): string {
    $baum = hc_menuepunkte();
    $z = array_map('esc_url', hc_linkziele());
    $pc = $handy = '';
    foreach ($baum[0] ?? [] as $p) {
        $kinder = $baum[$p->ID] ?? [];
        $pc .= $kinder ? '<li class="hat">' . hc_menuelink($p, ' aria-haspopup="true"') . hc_klappfeld($kinder, $baum) . '</li>' : '<li>' . hc_menuelink($p) . '</li>';
        if (!$kinder) { $handy .= hc_menuelink($p); continue; }
        $flach = [];
        foreach ($kinder as $k) array_push($flach, ...($baum[$k->ID] ?? [$k]));
        $alle = clone $p;
        $alle->title = hc('ueberblick');
        $handy .= '<details name="m"><summary>' . esc_html($p->title) . '</summary><ul>' . implode('', array_map(fn($x) => '<li>' . hc_menuelink($x) . '</li>', [$alle, ...$flach])) . '</ul></details>';
    }
    $tel = hc_wert('telefon');
    $mail = hc_wert('email');
    return hc_aktuell('<aside class="leiste" aria-label="Kontakt und Netzwerke"><div class="rand">
  <a href="' . $z['#hc-karte'] . '" target="_blank" rel="noopener" aria-label="' . hc_wert('adresse') . ', in Google Maps öffnen">' . hc_wert('adresse') . '</a>
  <a href="' . $z['#hc-tel'] . '">' . $tel . '</a>
  <a href="' . $z['#hc-mail'] . '">' . $mail . '</a>
  ' . hc_netz() . '
</div></aside>
<header class="kopf"><div class="rand">
  <a class="logo" href="' . esc_url(home_url('/')) . '" aria-label="' . esc_attr(hc('firma')) . ', Startseite">' . hc_logo(hc('firma')) . '</a>
  <nav aria-label="Hauptmenü"><ul class="menue">' . $pc . '</ul></nav>
  <a class="knopf" href="' . esc_url(hc_anfrageziel()) . '">' . esc_html(hc('knopf')) . '</a>
  <button class="burger" aria-expanded="false" aria-controls="mobil" aria-label="Menü"><i></i><i></i><i></i></button>
</div></header>
<div class="mobil" id="mobil" inert><div class="mobil-in">' . $handy . '
  <p><a class="knopf gross anruf" href="' . $z['#hc-tel'] . '">' . hc_symbol('tel') . 'Anrufen</a><a href="' . $z['#hc-mail'] . '">' . $mail . '</a></p>' . hc_netz() . '</div></div>
');
}
