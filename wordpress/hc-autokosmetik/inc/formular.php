<?php
// Anfrageformular: speichern, Fotos geschützt ablegen, per E-Mail schicken
defined('ABSPATH') || exit;

const HC_FOTOS = 6;
const HC_FOTO_MB = 15;

/** Das Formular selbst ist ein Baustein. Hier kommt nur das Feld dazu, das Automaten ausfüllen */
function hc_formular(string $titel = 'h3'): string {
    $f = preg_replace('~<form\b[^>]*>~', '$0<label class="hc-honig" aria-hidden="true">leer<input type="text" name="webseite" tabindex="-1" autocomplete="off"></label>', hc_baustein('formular'), 1);
    return $titel === 'h2' ? preg_replace('~<(/?)h3\b~', '<$1h2', $f) : $f;
}

add_action('init', function () {
    register_post_type('hc_anfrage', [
        'labels' => ['name' => 'Anfragen', 'singular_name' => 'Anfrage', 'edit_item' => 'Anfrage', 'search_items' => 'Anfragen suchen', 'not_found' => 'Keine Anfragen', 'not_found_in_trash' => 'Keine Anfragen im Papierkorb'],
        'public' => false, 'show_ui' => true, 'show_in_menu' => 'hc', 'supports' => ['title', 'editor'],
        'capability_type' => 'page', 'capabilities' => ['create_posts' => 'do_not_allow'], 'map_meta_cap' => true,
    ]);
});

/** Ordner für Kundenfotos: zufälliger Name, für Besucher gesperrt */
function hc_fotoordner(string $name): string {
    $basis = wp_upload_dir()['basedir'] . '/hc-anfragen';
    wp_mkdir_p("$basis/$name");
    if (!file_exists("$basis/.htaccess")) file_put_contents("$basis/.htaccess", "<IfModule mod_authz_core.c>\nRequire all denied\n</IfModule>\n<IfModule !mod_authz_core.c>\nDeny from all\n</IfModule>\n");
    foreach (["$basis/index.php", "$basis/$name/index.php"] as $leer) if (!file_exists($leer)) file_put_contents($leer, "<?php\n");
    return "$basis/$name";
}

/** Prüft die hochgeladenen Fotos. Rückgabe: Liste [temporäre Datei, Endung] oder null bei unerlaubten Dateien */
function hc_fotos_pruefen(array $f): ?array {
    if (!isset($f['tmp_name']) || !is_array($f['tmp_name'])) return [];
    if (count($f['tmp_name']) > HC_FOTOS) return null;
    $arten = ['image/jpeg' => 'jpg', 'image/png' => 'png', 'image/webp' => 'webp', 'image/gif' => 'gif', 'image/heic' => 'heic', 'image/heif' => 'heif', 'image/avif' => 'avif'];
    $gut = [];
    foreach ($f['tmp_name'] as $i => $tmp) {
        if ((int) $f['error'][$i] === UPLOAD_ERR_NO_FILE) continue;
        if ((int) $f['error'][$i] !== UPLOAD_ERR_OK || !is_uploaded_file($tmp) || $f['size'][$i] > HC_FOTO_MB * 1e6) return null;
        $art = (new finfo(FILEINFO_MIME_TYPE))->file($tmp); // Inhalt zählt, nicht der Dateiname
        if (!isset($arten[$art])) return null;
        $gut[] = [$tmp, $arten[$art]];
    }
    return $gut;
}

function hc_anfrage_verarbeiten(array $p, array $dateien): array {
    $p = wp_unslash($p);
    $feld = fn($k, $max) => mb_substr(sanitize_text_field(is_string($p[$k] ?? null) ? $p[$k] : ''), 0, $max);
    // Ausgefülltes Honigfeld: Automat. Er bekommt eine Erfolgsmeldung und nichts wird gespeichert
    if (!empty($p['webseite'])) return [true, 200];

    $d = ['Name' => $feld('name', 80), 'Kontakt' => $feld('kontakt', 120), 'Leistung' => $feld('leistung', 400), 'Zeitpunkt' => $feld('wann', 120)];
    $nachricht = mb_substr(sanitize_textarea_field(is_string($p['text'] ?? null) ? $p['text'] : ''), 0, 2000);
    $mail = is_email($d['Kontakt']) ? $d['Kontakt'] : '';
    if (mb_strlen($d['Name']) < 2 || $d['Leistung'] === '' || (!$mail && strlen(preg_replace('/\D/', '', $d['Kontakt'])) < 6)) return [false, 422];
    $fotos = hc_fotos_pruefen($dateien['fotos'] ?? []);
    if ($fotos === null) return [false, 422];

    // Höchstens 5 Anfragen je Absender in 10 Minuten; gespeichert wird nur ein Prüfwert der Adresse
    $sperre = 'hc_zahl_' . substr(wp_hash($_SERVER['REMOTE_ADDR'] ?? ''), 0, 16);
    $zahl = (int) get_transient($sperre);
    if ($zahl >= 5) return [false, 429];
    set_transient($sperre, $zahl + 1, 10 * MINUTE_IN_SECONDS);

    $text = '';
    foreach ($d as $k => $v) if ($v !== '') $text .= "$k: $v\n";
    $seite = esc_url_raw($feld('seite', 300));
    if ($seite !== '' && str_starts_with($seite, home_url('/'))) $text .= "Seite: $seite\n";
    if ($nachricht !== '') $text .= "\n$nachricht\n";

    // Erst speichern, dann senden: eine Anfrage geht so auch bei Mailproblemen nicht verloren
    $id = wp_insert_post(wp_slash(['post_type' => 'hc_anfrage', 'post_status' => 'private', 'post_title' => $d['Name'] . ', ' . mb_substr($d['Leistung'], 0, 80), 'post_content' => esc_html($text)]), true);
    $abgelegt = [];
    if ($fotos) {
        $name = wp_generate_password(24, false);
        $ordner = hc_fotoordner($name);
        foreach ($fotos as $i => [$tmp, $endung]) {
            $ziel = "$ordner/foto-" . ($i + 1) . ".$endung";
            if (move_uploaded_file($tmp, $ziel)) $abgelegt[] = $ziel;
        }
        if (!is_wp_error($id)) {
            update_post_meta($id, 'hc_ordner', $name);
            update_post_meta($id, 'hc_fotos', array_map('basename', $abgelegt));
        }
    }
    // Viele Postfächer nehmen höchstens 20 MB an. Größere Anhänge bleiben in WordPress
    $klein = array_sum(array_map('filesize', $abgelegt)) <= 12e6;
    if (count($abgelegt) < count($fotos)) $text .= "\nNicht alle Fotos ließen sich speichern.\n";
    if ($abgelegt) $text .= "\nFotos: " . count($abgelegt) . ($klein ? ' im Anhang' : ', zu groß für den Anhang') . (is_wp_error($id) ? '' : "\nAnsehen: " . admin_url("post.php?post=$id&action=edit")) . "\n";
    $gesendet = wp_mail(hc('empfaenger'), 'Anfrage über die Webseite: ' . $d['Name'], $text, $mail ? ["Reply-To: $mail"] : [], $klein ? $abgelegt : []);
    if (!is_wp_error($id)) update_post_meta($id, 'hc_mail', $gesendet ? 'gesendet' : 'nicht gesendet');
    return !$gesendet && is_wp_error($id) ? [false, 500] : [true, 200];
}

foreach (['wp_ajax_', 'wp_ajax_nopriv_'] as $vor) {
    add_action($vor . 'hc_anfrage', function () {
        [$ok, $status] = hc_anfrage_verarbeiten($_POST, $_FILES);
        wp_send_json(['ok' => $ok], $status);
    });
}

add_filter('manage_hc_anfrage_posts_columns', fn($s) => $s + ['hc_fotos' => 'Fotos', 'hc_mail' => 'E-Mail-Versand']);
add_action('manage_hc_anfrage_posts_custom_column', function ($spalte, $id) {
    if ($spalte === 'hc_mail') echo esc_html((string) get_post_meta($id, 'hc_mail', true));
    if ($spalte === 'hc_fotos') echo count((array) (get_post_meta($id, 'hc_fotos', true) ?: []));
}, 10, 2);

// Fotos einer Anfrage sehen nur Angemeldete, die die Anfrage öffnen dürfen
add_action('add_meta_boxes_hc_anfrage', function ($s) {
    $fotos = (array) (get_post_meta($s->ID, 'hc_fotos', true) ?: []);
    if (!$fotos) return;
    add_meta_box('hc-fotos', 'Fotos', function () use ($s, $fotos) {
        foreach (array_keys($fotos) as $i) {
            $u = esc_url(wp_nonce_url(admin_url("admin-post.php?action=hc_foto&post=$s->ID&nr=$i"), "hc_foto_$s->ID"));
            echo "<a href=\"$u\" target=\"_blank\"><img src=\"$u\" alt=\"Foto " . ($i + 1) . '" loading="lazy" style="height:180px;margin:0 8px 8px 0"></a>';
        }
    }, 'hc_anfrage', 'normal', 'high');
});
function hc_fotopfad(int $id): string {
    $name = (string) get_post_meta($id, 'hc_ordner', true);
    return preg_match('/^[A-Za-z0-9]{24}$/', $name) ? wp_upload_dir()['basedir'] . "/hc-anfragen/$name" : '';
}
add_action('admin_post_hc_foto', function () {
    $id = absint($_GET['post'] ?? 0);
    check_admin_referer("hc_foto_$id");
    if (get_post_type($id) !== 'hc_anfrage' || !current_user_can('edit_post', $id)) wp_die('Keine Berechtigung.');
    $name = ((array) get_post_meta($id, 'hc_fotos', true))[absint($_GET['nr'] ?? 0)] ?? '';
    $datei = hc_fotopfad($id) . '/' . basename((string) $name);
    if ($name === '' || !is_file($datei)) wp_die('Das Foto gibt es nicht mehr.');
    nocache_headers();
    header('Content-Type: ' . (new finfo(FILEINFO_MIME_TYPE))->file($datei));
    header('X-Content-Type-Options: nosniff');
    header('Content-Length: ' . filesize($datei));
    readfile($datei);
    exit;
});
// Wird eine Anfrage endgültig gelöscht, verschwinden auch ihre Fotos
add_action('before_delete_post', function ($id) {
    if (get_post_type($id) !== 'hc_anfrage') return;
    $ordner = hc_fotopfad($id);
    if ($ordner === '' || !is_dir($ordner)) return;
    foreach (glob("$ordner/{foto-*,index.php}", GLOB_BRACE) ?: [] as $datei) unlink($datei);
    @rmdir($ordner);
});
