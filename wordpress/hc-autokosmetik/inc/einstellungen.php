<?php
// Angaben, die auf vielen Seiten vorkommen, dazu Startfilm und Formulartexte
defined('ABSPATH') || exit;

const HC_PEXELS_FILM = 'https://videos.pexels.com/video-files/';

/** Schlüssel => [Gruppe, Beschriftung, Art, Standard, Hinweis] */
function hc_felder(): array {
    static $f = null;
    if ($f !== null) return $f;
    $f = [
        'firma'       => ['Kontakt', 'Firmenname', 'text', 'HC-Autokosmetik'],
        'strasse'     => ['Kontakt', 'Straße und Hausnummer', 'text', 'Nordring 48', 'In Fließtexten steht die Straße als normaler Text. Bei einem Umzug auch dort ändern.'],
        'plzort'      => ['Kontakt', 'PLZ und Ort', 'text', '67069 Ludwigshafen-Oppau'],
        'telefon'     => ['Kontakt', 'Telefon', 'text', '0176 64605068'],
        'whatsapp'    => ['Kontakt', 'WhatsApp-Nummer', 'text', '0176 64605068'],
        'email'       => ['Kontakt', 'E-Mail', 'email', 'info@hc-autokosmetik.de'],
        'zeiten'      => ['Kontakt', 'Öffnungszeiten', 'textarea', 'werden noch ergänzt', 'Jede Zeile erscheint als eigene Zeile.'],
        'route'       => ['Kontakt', 'Link „Route planen“', 'url', 'https://www.google.com/maps/dir/?api=1&destination=Nordring+48+67069+Ludwigshafen'],
        'instagram'   => ['Kontakt', 'Instagram', 'url', 'https://www.instagram.com/hcautokosmetik/'],
        'tiktok'      => ['Kontakt', 'TikTok', 'url', 'https://www.tiktok.com/@hc.autokosmetik'],
        'google'      => ['Kontakt', 'Link zum Google-Profil', 'url', 'https://www.google.com/maps?cid=16977670567434882055'],
        'bewertungen' => ['Kontakt', 'Anzahl der Google-Rezensionen', 'text', '20', 'Note und Zitate stehen im Baustein „Google-Bewertungen“.'],
        'kurztext'    => ['Kontakt', 'Kurzbeschreibung des Betriebs für Google', 'text', 'Fahrzeugaufbereitung, Felgenaufbereitung und Felgenveredelung in Ludwigshafen-Oppau.'],
        'orte'        => ['Kontakt', 'Einzugsgebiet für Google', 'textarea', "Ludwigshafen\nMannheim\nFrankenthal\nMutterstadt\nSpeyer\nWorms\nViernheim\nBad Dürkheim\nHeidelberg\nGrünstadt\nMaxdorf", 'Ein Ort je Zeile. Die Orte in der Fußzeile stehen im Baustein „Fußzeile“.'],
        'knopf'       => ['Kontakt', 'Beschriftung des Knopfs im Kopf', 'text', 'Termin anfragen'],
        'ueberblick'  => ['Kontakt', 'Erster Punkt in den Listen des Handymenüs', 'text', 'Alle Leistungen im Überblick'],
        'empfaenger'  => ['Anfrageformular', 'Anfragen gehen an', 'email', 'info@hc-autokosmetik.de'],
        'f_danke'     => ['Anfrageformular', 'Überschrift nach dem Absenden', 'text', 'Danke für Ihre Anfrage'],
        'f_danach'    => ['Anfrageformular', 'Text nach dem Absenden', 'textarea', 'Ihre Angaben sind bei uns angekommen. Wir melden uns mit einer Einschätzung und einem Terminvorschlag.'],
        'f_sendet'    => ['Anfrageformular', 'Knopf während des Sendens', 'text', 'Wird gesendet …'],
        'f_name'      => ['Anfrageformular', 'Hinweis: Name fehlt', 'text', 'Bitte tragen Sie Ihren Namen ein.'],
        'f_kontakt'   => ['Anfrageformular', 'Hinweis: Telefon oder E-Mail fehlt', 'text', 'Bitte tragen Sie eine Telefonnummer oder E-Mail-Adresse ein.'],
        'f_leistung'  => ['Anfrageformular', 'Hinweis: Leistung fehlt', 'text', 'Bitte wählen Sie etwas aus, auch „Weiß ich noch nicht“ geht.'],
        'f_senden'    => ['Anfrageformular', 'Hinweis: Senden hat nicht geklappt', 'text', 'Das Senden hat nicht geklappt. Bitte rufen Sie an oder schreiben Sie uns per WhatsApp.'],
        'f_fotos'     => ['Anfrageformular', 'Hinweis: zu viele oder zu große Fotos', 'text', 'Nicht alles wurde übernommen. Möglich sind 6 Bilder mit je höchstens 15 MB.'],
        'f_zu'        => ['Anfrageformular', 'Anfang der vorausgefüllten Nachricht', 'text', 'Anfrage zu:', 'Danach folgt der Name der Leistung.'],
        'f_farbe'     => ['Anfrageformular', 'Anfang der Nachricht aus dem Farbwähler', 'text', 'Gewünschte Oberfläche:'],
        'f_anfragen'  => ['Anfrageformular', 'Knöpfe im Rundgang und Farbwähler', 'text', 'anfragen', 'Steht nach dem gewählten Namen, zum Beispiel „Lack anfragen“.'],
        'f_spielen'   => ['Anfrageformular', 'Knopf bei angehaltenem Startfilm', 'text', 'Film abspielen', 'Den Text „Film anhalten“ ändern Sie auf der Startseite.'],
        'bild_logo'   => ['Bilder', 'Logo in Kopf und Fuß', 'bild', 'https://www.hc-autokosmetik.de/wp-content/uploads/2026/12/weiss-rot-scaled.png'],
        'bild_teilen' => ['Bilder', 'Vorschaubild für WhatsApp und Facebook (1200 × 630)', 'bild', 'bilder/vorschau.jpg'],
        'bild_lader'  => ['Bilder', 'Felge der Ladeanimation (quadratisch, freigestellt)', 'bild', 'bilder/lader-felge.webp'],
        'bild_nabe'   => ['Bilder', 'Zeichen in der Mitte der Ladeanimation', 'bild', 'bilder/lader-hc.webp'],
        'bild_film'   => ['Startfilm', 'Standbild, bis der Film läuft', 'bild', 'bilder/film-start.jpg'],
    ];
    foreach ([['6872081', 25, '0.6', '5.6', '0.7', '50% 60%'], ['6157907', 30, '0.3', '4.3', '0.7', '50% 50%'], ['13643108', 24, '1.6', '4.6', '0.5', '50% 45%']] as $i => [$id, $fps, $von, $bis, $tempo, $mitte]) {
        $n = $i + 1;
        $url = fn($g) => HC_PEXELS_FILM . "$id/$id-hd_{$g}_{$fps}fps.mp4";
        $f["film{$n}_pc"] = ['Startfilm', "Szene $n: Video", 'video', $url('1920_1080'), $n > 1 ? 'Ohne Video fällt die Szene weg.' : 'MP4 im Querformat, möglichst unter 5 MB. Der Ton bleibt aus.'];
        $f["film{$n}_handy"] = ['Startfilm', "Szene $n: kleinere Fassung fürs Handy", 'video', $url('1280_720'), 'Leer lassen, dann läuft am Handy dasselbe Video.'];
        $f["film{$n}_von"] = ['Startfilm', "Szene $n: beginnt bei Sekunde", 'zahl', $von];
        $f["film{$n}_bis"] = ['Startfilm', "Szene $n: endet bei Sekunde", 'zahl', $bis, '0 bedeutet bis zum Schluss.'];
        $f["film{$n}_tempo"] = ['Startfilm', "Szene $n: Tempo", 'zahl', $tempo, '1 ist normal, 0,5 ist halb so schnell.'];
        $f["film{$n}_mitte"] = ['Startfilm', "Szene $n: Bildmitte am PC", 'lage', $mitte, 'Waagerecht und senkrecht, zum Beispiel 50% 60%.'];
    }
    return $f;
}

function hc(string $k): string {
    $alle = get_option('hc', []);
    return (string) ($alle[$k] ?? hc_felder()[$k][3] ?? '');
}

/** Bild oder Video einer Einstellung: Nummer aus der Mediathek, volle Adresse oder Datei im Theme */
function hc_datei(string $k): string {
    $w = hc($k);
    if ($w === '') return '';
    if (ctype_digit($w)) return (string) wp_get_attachment_url((int) $w);
    return str_starts_with($w, 'http') ? $w : get_template_directory_uri() . "/$w";
}

function hc_film(): array {
    $szenen = [];
    for ($n = 1; $n <= 3; $n++) {
        $pc = hc_datei("film{$n}_pc");
        if ($pc !== '') $szenen[] = [$pc, hc_datei("film{$n}_handy"), (float) hc("film{$n}_von"), (float) hc("film{$n}_bis"), (float) hc("film{$n}_tempo") ?: 1, hc("film{$n}_mitte")];
    }
    return $szenen;
}

/** 0176 … wird zu 49176… */
function hc_nummer(string $anzeige): string {
    $n = preg_replace('/\(0\)|[^\d+]/', '', $anzeige);
    return str_starts_with($n, '+') ? substr($n, 1) : (str_starts_with($n, '00') ? substr($n, 2) : (str_starts_with($n, '0') ? '49' . substr($n, 1) : $n));
}

/** Platzhalter-Links in den Inhalten => echte Adresse */
function hc_linkziele(): array {
    return ['#hc-tel' => 'tel:+' . hc_nummer(hc('telefon')), '#hc-mail' => 'mailto:' . hc('email'), '#hc-wa' => 'https://wa.me/' . hc_nummer(hc('whatsapp')),
        '#hc-insta' => hc('instagram'), '#hc-tiktok' => hc('tiktok'), '#hc-google' => hc('google'), '#hc-route' => hc('route'),
        '#hc-karte' => 'https://www.google.com/maps/search/?api=1&query=' . rawurlencode(hc('firma') . ', ' . hc('strasse') . ', ' . hc('plzort'))];
}

/** Platzhalter-Texte in den Inhalten => fertiges HTML */
function hc_wert(string $k): string {
    return match ($k) {
        'adresse' => esc_html(hc('strasse') . ', ' . hc('plzort')),
        'zeiten' => nl2br(esc_html(hc('zeiten')), false),
        'telefon', 'email', 'bewertungen', 'firma' => esc_html(hc($k)),
        default => '',
    };
}
// Für Impressum und Datenschutz, die im normalen Editor stehen
foreach (['adresse', 'firma'] as $k) add_shortcode("hc_$k", fn() => hc_wert($k));
add_shortcode('hc_telefon', fn() => '<a href="tel:+' . esc_attr(hc_nummer(hc('telefon'))) . '">' . hc_wert('telefon') . '</a>');
add_shortcode('hc_email', fn() => '<a href="mailto:' . esc_attr(hc('email')) . '">' . hc_wert('email') . '</a>');

add_filter('option_page_capability_hc', fn() => 'edit_pages');
add_action('admin_init', fn() => register_setting('hc', 'hc', ['sanitize_callback' => 'hc_pruefe_einstellungen']));
function hc_pruefe_einstellungen($neu): array {
    $sauber = (array) get_option('hc', []);
    foreach (hc_felder() as $k => $feld) {
        if (!isset($neu[$k])) continue;
        $v = trim((string) $neu[$k]);
        $sauber[$k] = match ($feld[2]) {
            'email' => sanitize_email($v) ?: ($sauber[$k] ?? $feld[3]),
            'url' => esc_url_raw($v),
            'textarea' => sanitize_textarea_field($v),
            'bild', 'video' => ctype_digit($v) ? $v : ($v === $feld[3] ? $v : esc_url_raw($v)),
            'zahl' => (string) max(0, (float) str_replace(',', '.', $v)),
            'lage' => preg_match('/^\d{1,3}% \d{1,3}%$/', $v) ? $v : '50% 50%',
            default => sanitize_text_field($v),
        };
    }
    return $sauber;
}

add_action('admin_menu', function () {
    add_menu_page('HC-Autokosmetik', 'HC-Autokosmetik', 'edit_pages', 'hc', 'hc_einstellungsseite', 'dashicons-car', 3);
    add_submenu_page('hc', 'Einstellungen', 'Einstellungen', 'edit_pages', 'hc', 'hc_einstellungsseite');
}, 9); // vor den Anfragen anmelden, sonst verdrängen sie die Einstellungen

add_action('admin_enqueue_scripts', function ($seite) {
    if ($seite !== 'toplevel_page_hc') return;
    wp_enqueue_media();
    wp_enqueue_script('hc-verwaltung', hc_theme('editor/verwaltung.js'), ['media-editor'], null, true);
    wp_localize_script('hc-verwaltung', 'hcVerwaltung', ['ajax' => admin_url('admin-ajax.php'), 'nonce' => wp_create_nonce('hc_schritt')]);
});

function hc_einstellungsseite(): void {
    echo '<div class="wrap"><h1>HC-Autokosmetik</h1>';
    settings_errors();
    do_action('hc_hinweise');
    echo '<h2>Seiten bearbeiten</h2><p>Seite öffnen und oben auf <strong>✎ Texte &amp; Bilder bearbeiten</strong> klicken. Alle Seiten stehen unter <a href="' . esc_url(admin_url('edit.php?post_type=page')) . '">Seiten</a>, das Menü unter <a href="' . esc_url(admin_url('nav-menus.php')) . '">Design → Menüs</a>. Teile, die auf vielen Seiten stehen, ändern Sie hier einmal für alle:</p><p>';
    foreach (HC_BAUSTEINE as $k => $name) {
        $s = hc_seite("baustein-$k");
        if ($s) echo '<a class="button" href="' . esc_url(hc_editorlink($s->ID)) . '">' . esc_html($name) . '</a> ';
    }
    echo '</p><form method="post" action="options.php">';
    settings_fields('hc');
    $gruppe = '';
    foreach (hc_felder() as $k => $feld) {
        [$g, $titel, $art] = $feld;
        if ($g !== $gruppe) {
            echo ($gruppe ? '</table>' : '') . '<h2 id="' . esc_attr(sanitize_title($g)) . '">' . esc_html($g) . '</h2><table class="form-table" role="presentation">';
            $gruppe = $g;
        }
        $id = "hc-$k";
        $attr = 'id="' . esc_attr($id) . '" name="hc[' . esc_attr($k) . ']"';
        echo '<tr><th scope="row"><label for="' . esc_attr($id) . '">' . esc_html($titel) . '</label></th><td>';
        if ($art === 'textarea') echo "<textarea $attr rows=\"4\" class=\"large-text\" style=\"max-width:40em\">" . esc_textarea(hc($k)) . '</textarea>';
        elseif ($art === 'bild' || $art === 'video') {
            $url = esc_url(hc_datei($k));
            $stil = 'style="display:' . ($url ? 'block' : 'none') . ';max-width:260px;max-height:150px;background:#3a3f45;margin-bottom:8px"';
            echo $art === 'bild' ? "<img src=\"$url\" alt=\"\" $stil>" : "<video src=\"$url\" muted controls preload=\"none\" $stil></video>";
            echo "<input type=\"hidden\" $attr value=\"" . esc_attr(hc($k)) . '"><button type="button" class="button" data-hc-waehlen="' . $art . '">' . ($art === 'bild' ? 'Bild wählen' : 'Video wählen') . '</button> <button type="button" class="button-link" data-hc-leeren>' . ($art === 'bild' ? 'Standard' : 'Entfernen') . '</button>';
            if ($art === 'bild') echo '<span hidden data-hc-standard="' . esc_attr($feld[3]) . '" data-hc-adresse="' . esc_url(str_starts_with($feld[3], 'http') ? $feld[3] : get_template_directory_uri() . '/' . $feld[3]) . '"></span>';
        } else echo '<input type="' . ($art === 'email' ? 'email' : 'text') . "\" $attr value=\"" . esc_attr($art === 'zahl' ? str_replace('.', ',', hc($k)) : hc($k)) . '" class="' . (in_array($art, ['zahl', 'lage'], true) ? 'small-text" style="width:7em' : 'regular-text') . '">';
        if (!empty($feld[4])) echo '<p class="description">' . esc_html($feld[4]) . '</p>';
        echo '</td></tr>';
    }
    echo '</table>';
    submit_button('Speichern');
    echo '</form></div>';
}
