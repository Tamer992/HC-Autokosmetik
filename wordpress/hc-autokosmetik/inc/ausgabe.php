<?php
// Macht aus dem gespeicherten Inhalt einer Seite fertiges HTML
defined('ABSPATH') || exit;

const HC_BAUSTEINE = ['bewertungen' => 'Google-Bewertungen', 'kontaktwege' => 'Kontaktangaben am Formular', 'formular' => 'Anfrageformular', 'fuss' => 'Fußzeile'];

/** Seiten mit hc_typ stammen aus dem Theme und werden direkt auf der Seite bearbeitet */
function hc_typ(int $id): string { return $id ? (string) get_post_meta($id, 'hc_typ', true) : ''; }
function hc_themeseite(int $id): bool { return hc_typ($id) !== ''; }
function hc_meta(string $k): string { return is_page() ? (string) get_post_meta(get_queried_object_id(), "hc_$k", true) : ''; }

function hc_bearbeiten(): bool {
    if (!isset($_GET['hc-bearbeiten']) || !is_page()) return false;
    $id = get_queried_object_id();
    return hc_themeseite($id) && current_user_can('edit_post', $id);
}

/** Seite über ihren ursprünglichen Pfad, auch nach dem Umbenennen */
function hc_seite(string $quelle): ?WP_Post {
    static $merker = [];
    return $merker[$quelle] ??= get_posts(['post_type' => 'page', 'post_status' => ['publish', 'private'], 'numberposts' => 1, 'meta_key' => 'hc_quelle', 'meta_value' => $quelle])[0] ?? null;
}
function hc_adresse(string $quelle): string {
    $s = hc_seite($quelle);
    return $s ? get_permalink($s) : home_url("/$quelle/");
}

function hc_json(string $datei): array {
    static $merker = [];
    $pfad = get_template_directory() . "/inhalt/$datei.json";
    return $merker[$datei] ??= is_readable($pfad) ? (array) json_decode((string) file_get_contents($pfad), true) : [];
}
function hc_symbol(string $k): string { return (string) (hc_json('symbole')[$k] ?? ''); }

/** Links auf die gerade offene Seite kennzeichnen */
function hc_aktuell(string $html): string {
    if (!is_page() || is_front_page()) return $html;
    $h = 'href="' . esc_url(get_permalink(get_queried_object_id())) . '"';
    return str_replace([$h, $h . ' aria-current="page" aria-current="page"'], [$h . ' aria-current="page"', $h . ' aria-current="page"'], $html);
}

/** „Auf dieser Seite“: alle sichtbaren Abschnitte mit Namen und Sprungziel */
function hc_sprungleiste(string $inhalt): string {
    preg_match_all('~<section\b[^>]*>~', $inhalt, $abschnitte);
    $li = '';
    foreach ($abschnitte[0] as $a) {
        if (preg_match('~\shidden\b~', $a) || !preg_match('~\sid="([^"]+)"~', $a, $id) || !preg_match('~\sdata-punkt="([^"]+)"~', $a, $name)) continue;
        $li .= "<li><a href=\"#$id[1]\">$name[1]</a></li>";
    }
    return $li === '' ? '' : '<nav class="wp-block-rank-math-toc-block ueberblick" aria-label="Auf dieser Seite"><div class="rand"><b>Auf dieser Seite</b><ul>' . $li . '</ul></div></nav>';
}

function hc_filmfeld(): string {
    return '<div class="film" aria-hidden="true"><video muted playsinline preload="auto" poster="' . esc_url(hc_datei('bild_film')) . '"></video><video muted playsinline preload="none"></video></div>';
}

/** Platzhalter wie [hc_formular] oder [hc_symbol:wa] */
function hc_platzhalter(string $name, WP_Post $seite): string {
    if (str_starts_with($name, 'symbol:')) return hc_symbol(substr($name, 7));
    return match ($name) {
        'sprungleiste' => hc_sprungleiste($seite->post_content),
        'film' => hc_filmfeld(),
        'logo' => hc_logo(hc('firma')),
        'zierlogo' => hc_logo(''),
        'formular' => hc_formular(),
        'formular:h2' => hc_formular('h2'),
        'netz' => hc_netz(),
        default => isset(HC_BAUSTEINE[$name]) ? hc_baustein($name) : '',
    };
}

/** Fertiges HTML. Beim Bearbeiten bleiben Platzhalter erkennbar, damit sie unverändert gespeichert werden */
function hc_inhalt(WP_Post $seite, ?bool $bearbeiten = null): string {
    $bearbeiten ??= hc_bearbeiten();
    $html = preg_replace_callback('~(<span data-wert="([a-z]+)">).*?</span>~s', fn($m) => $m[1] . hc_wert($m[2]) . '</span>', $seite->post_content);
    if (!$bearbeiten) {
        foreach (hc_linkziele() as $marke => $ziel) $html = str_replace('href="' . $marke . '"', 'href="' . esc_url($ziel) . '"', $html);
        if (!str_contains($seite->post_content, 'id="kontakt"')) $html = str_replace('href="#kontakt"', 'href="' . esc_url(hc_anfrageziel()) . '"', $html);
        $html = wp_filter_content_tags(hc_aktuell($html), 'template');
    }
    return preg_replace_callback('~\[hc_([a-z]+(?::\w+)?)\]~', function ($m) use ($bearbeiten, $seite) {
        $fertig = hc_platzhalter($m[1], $seite);
        return $bearbeiten ? '<span data-fest="hc_' . $m[1] . '">' . $fertig . '</span>' : $fertig;
    }, $html);
}

/** Teil, der auf vielen Seiten steht: private Seite, bearbeitbar wie jede andere. Die äußere Hülle gibt es nur dort */
function hc_baustein(string $art): string {
    $s = hc_seite("baustein-$art");
    return $s ? preg_replace('~^\s*<section class="hc-teil[^"]*">|</section>\s*$~', '', hc_inhalt($s, false)) : '';
}

/** Seite aus dem normalen WordPress-Editor */
function hc_textseite(string $titel, string $text): string {
    return '<section class="rechtstext"><div class="rand"><nav class="krumen" aria-label="Pfad"><ol><li><a href="' . esc_url(home_url('/')) . '">Startseite</a></li><li aria-current="page">' . esc_html($titel) . '</li></ol></nav><h1><strong>' . esc_html($titel) . '</strong></h1>' . $text . '</div></section>';
}

function hc_koerperklasse(): string {
    return trim((is_admin_bar_showing() ? 'admin-bar' : '') . (hc_bearbeiten() ? ' hc-bearbeiten' : ''));
}
