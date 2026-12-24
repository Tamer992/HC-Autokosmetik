<?php
// Texte, Bilder und Links direkt auf der Seite ändern
defined('ABSPATH') || exit;

function hc_editorlink(int $id): string { return add_query_arg('hc-bearbeiten', '1', get_permalink($id)); }

add_action('admin_bar_menu', function ($leiste) {
    if (is_admin() || !current_user_can('edit_pages')) return;
    $id = is_page() ? get_queried_object_id() : 0;
    if (is_404() && ($s = hc_seite('404'))) $id = $s->ID;
    if (hc_themeseite($id) && current_user_can('edit_post', $id)) {
        $an = hc_bearbeiten();
        $leiste->add_node(['id' => 'hc-bearbeiten', 'title' => $an ? 'Bearbeiten beenden' : '✎ Texte &amp; Bilder bearbeiten', 'href' => $an ? get_permalink($id) : hc_editorlink($id)]);
    }
    $leiste->add_node(['id' => 'hc-ueberall', 'title' => 'Auf allen Seiten', 'href' => admin_url('admin.php?page=hc')]);
    foreach (HC_BAUSTEINE as $k => $name) {
        $s = hc_seite("baustein-$k");
        if ($s) $leiste->add_node(['parent' => 'hc-ueberall', 'id' => "hc-$k", 'title' => esc_html($name), 'href' => hc_editorlink($s->ID)]);
    }
    if (current_user_can('edit_theme_options')) $leiste->add_node(['parent' => 'hc-ueberall', 'id' => 'hc-menue', 'title' => 'Menü', 'href' => admin_url('nav-menus.php')]);
    $leiste->add_node(['parent' => 'hc-ueberall', 'id' => 'hc-angaben', 'title' => 'Kontaktdaten, Logo, Startfilm', 'href' => admin_url('admin.php?page=hc')]);
}, 80);

// Redakteure dürfen auch das Menü ändern, sonst fehlt ihnen ein Teil der Texte
add_filter('user_has_cap', function ($hat) {
    if (!empty($hat['edit_pages']) && (($GLOBALS['pagenow'] ?? '') === 'nav-menus.php' || hc_menue_ajax())) $hat['edit_theme_options'] = true;
    return $hat;
});
function hc_menue_ajax(): bool {
    return wp_doing_ajax() && in_array($_REQUEST['action'] ?? '', ['add-menu-item', 'menu-get-metabox', 'menu-quick-search', 'menu-locations-save'], true);
}
add_action('admin_menu', fn() => add_submenu_page('hc', 'Menü', 'Menü', 'edit_pages', 'nav-menus.php'), 20);

add_action('wp_enqueue_scripts', function () {
    if (!hc_bearbeiten()) return;
    $id = get_queried_object_id();
    wp_enqueue_media();
    wp_enqueue_style('hc-editor', hc_theme('editor/editor.css'), [], null);
    wp_enqueue_script('hc-editor', hc_theme('editor/editor.js'), ['media-editor'], null, true);
    $teile = [];
    foreach (HC_BAUSTEINE as $k => $name) {
        $s = hc_seite("baustein-$k");
        if ($s) $teile["hc_$k"] = [$name, hc_editorlink($s->ID)];
    }
    $angaben = admin_url('admin.php?page=hc');
    $teile += ['hc_film' => ['Startfilm', "$angaben#startfilm"], 'hc_logo' => ['Logo', "$angaben#bilder"], 'hc_zierlogo' => ['Logo', "$angaben#bilder"], 'hc_netz' => ['Netzwerke', "$angaben#kontakt"]];
    wp_localize_script('hc-editor', 'hcEditor', [
        'ajax' => admin_url('admin-ajax.php'), 'nonce' => wp_create_nonce("hc_speichern_$id"), 'id' => $id, 'stand' => get_post($id)->post_modified_gmt,
        'teile' => $teile, 'angaben' => "$angaben#kontakt",
        'ziele' => array_merge([['#kontakt', 'Anfrageformular'], ['#hc-tel', 'Anrufen'], ['#hc-wa', 'WhatsApp'], ['#hc-mail', 'E-Mail'], ['#hc-route', 'Route planen'], ['#hc-karte', 'Adresse in Google Maps'], ['#hc-google', 'Google-Profil'], ['#hc-insta', 'Instagram'], ['#hc-tiktok', 'TikTok']],
            array_map(fn($s) => [get_permalink($s), $s->post_title], get_pages(['sort_column' => 'post_title']) ?: [])),
    ]);
});

/** Von den style-Angaben bleiben Lage, Bildausschnitt, Farbpunkte und Hintergrundbilder */
function hc_stil(string $stil): string {
    static $muster = null;
    $prozent = '-?\d{1,3}(?:\.\d+)?%';
    $muster ??= [
        'left|top|--x|--y|--teil' => $prozent,
        'object-position' => "$prozent $prozent",
        '--gross|--z' => '\d{1,2}(?:\.\d+)?',
        '--zoom' => '(?:\d{1,3}%|cover)',
        '--f|--ton' => '(?:#[0-9a-f]{3,8}|linear-gradient\([#\w\s.,%]+\))',
        '--bild' => 'url\((?:https?://|%%)[^"\'()<>\s\\\\]+\)',
    ];
    $gut = [];
    foreach (explode(';', html_entity_decode($stil, ENT_QUOTES)) as $d) {
        [$k, $w] = array_map('trim', explode(':', $d, 2) + ['', '']);
        $w = preg_replace('~^url\(\s*["\']?(.*?)["\']?\s*\)$~', 'url($1)', $w);
        foreach ($muster as $namen => $m) {
            if (in_array($k, explode('|', $namen), true) && preg_match("~^$m$~iD", $w)) $gut[] = "$k:$w";
        }
    }
    return implode(';', $gut);
}

/** Lässt nur Elemente und Attribute durch, aus denen die Seiten bestehen; Skripte fallen weg */
function hc_saeubern(string $html): string {
    // wp_kses würde die eigenen Stilwerte streichen: geprüft zwischenlagern und danach zurücksetzen
    $html = preg_replace('~\sdata-hc-stil="[^"]*"~i', '', $html);
    $html = preg_replace_callback('~\sstyle="([^"]*)"~i', fn($m) => ' data-hc-stil="' . base64_encode(hc_stil($m[1])) . '"', $html);
    $html = preg_replace('~<(script|style|iframe|object|embed|template)\b[^>]*>.*?</\1\s*>~is', '', $html);
    $html = preg_replace('~<!--.*?-->~s', '', $html);
    $alle = array_fill_keys(['class', 'id', 'data-*', 'hidden', 'lang', 'role', 'tabindex', 'title', 'aria-hidden', 'aria-label', 'aria-labelledby', 'aria-controls',
        'aria-current', 'aria-describedby', 'aria-expanded', 'aria-live', 'aria-pressed', 'aria-haspopup'], true);
    $mit = [
        'a' => ['href', 'rel', 'target'], 'button' => ['type'], 'details' => ['open', 'name'], 'form' => ['novalidate'], 'label' => ['for'], 'th' => ['scope'],
        'img' => ['src', 'srcset', 'sizes', 'alt', 'width', 'height', 'loading', 'fetchpriority', 'decoding'],
        'input' => ['type', 'name', 'value', 'checked', 'required', 'maxlength', 'autocomplete', 'accept', 'multiple', 'min', 'max', 'step'],
        'textarea' => ['name', 'rows', 'maxlength', 'required'],
    ];
    $erlaubt = [];
    foreach (explode(' ', 'section article nav div span p h1 h2 h3 h4 ul ol li dl dt dd br strong em b small header footer blockquote i figure figcaption summary table thead tbody tr td fieldset legend') as $t) $erlaubt[$t] = $alle;
    foreach ($mit as $t => $attr) $erlaubt[$t] = $alle + array_fill_keys($attr, true);
    $html = wp_kses($html, $erlaubt, ['http', 'https', 'mailto', 'tel']);
    return preg_replace_callback('~\sdata-hc-stil="([A-Za-z0-9+/=]*)"~', function ($m) {
        $stil = hc_stil((string) base64_decode($m[1]));
        return $stil === '' ? '' : ' style="' . esc_attr($stil) . '"';
    }, $html);
}

/** Speichert fertig geprüften Inhalt, ohne dass WordPress ihn für Redakteure ein zweites Mal kürzt */
function hc_ohne_kses(callable $tun) {
    $aktiv = has_filter('content_save_pre', 'wp_filter_post_kses') !== false;
    if ($aktiv) kses_remove_filters();
    try {
        return $tun();
    } finally {
        if ($aktiv) kses_init_filters();
    }
}

/** Neuen Inhalt schreiben, der bisherige bleibt als frühere Fassung erhalten */
function hc_inhalt_schreiben(int $id, string $html) {
    wp_save_post_revision($id);
    return hc_ohne_kses(fn() => wp_update_post(wp_slash(['ID' => $id, 'post_content' => $html]), true));
}

function hc_pruefe_anfrage(): int {
    $id = absint($_POST['id'] ?? 0);
    if (!check_ajax_referer("hc_speichern_$id", 'nonce', false)) wp_send_json(['ok' => false, 'grund' => 'nonce'], 403);
    if (!current_user_can('edit_post', $id) || !hc_themeseite($id)) wp_send_json(['ok' => false, 'grund' => 'Keine Berechtigung für diese Seite.'], 403);
    return $id;
}

add_action('wp_ajax_hc_speichern', function () {
    $id = hc_pruefe_anfrage();
    if (($_POST['stand'] ?? '') !== get_post($id)->post_modified_gmt) {
        wp_send_json(['ok' => false, 'grund' => 'Die Seite wurde inzwischen an anderer Stelle geändert. Bitte neu laden.'], 409);
    }
    $roh = is_string($_POST['inhalt'] ?? null) ? wp_unslash($_POST['inhalt']) : '';
    $html = hc_saeubern($roh);
    // Schutz vor Datenverlust: eine leere oder abgeschnittene Übertragung überschreibt nichts
    if (!str_contains($html, '<section') || !str_ends_with(rtrim($roh), '<!--ende-->')) {
        wp_send_json(['ok' => false, 'grund' => 'Der Inhalt ist leer oder unvollständig und wurde nicht gespeichert.'], 422);
    }
    $r = hc_inhalt_schreiben($id, $html);
    if (is_wp_error($r)) wp_send_json(['ok' => false, 'grund' => $r->get_error_message()], 500);
    wp_send_json(['ok' => true, 'stand' => get_post($id)->post_modified_gmt]);
});

add_action('wp_ajax_hc_nonce', function () {
    $id = absint($_POST['id'] ?? 0);
    if (!current_user_can('edit_post', $id)) wp_send_json(['ok' => false], 403);
    wp_send_json(['ok' => true, 'nonce' => wp_create_nonce("hc_speichern_$id")]);
});

/** Alle Seiten mit Inhalt aus dem Theme */
function hc_seiten(): array {
    return get_posts(['post_type' => 'page', 'post_status' => ['publish', 'draft', 'private', 'pending', 'future'], 'numberposts' => -1, 'meta_key' => 'hc_typ', 'orderby' => 'ID', 'order' => 'ASC']);
}

/** Stand aus der Datenbank, direkt vor dem Schreiben: sonst ginge verloren, was gerade jemand anderes gespeichert hat */
function hc_frisch(int $id): WP_Post {
    clean_post_cache($id);
    return get_post($id);
}

/** Setzt für ein Bild ein anderes aus der Mediathek ein. Schlüssel: „px:123“ (Pexels) oder „wp:45“ (Mediathek) */
function hc_bild_ersetzen(string $html, string $schluessel, int $neu, bool $mit_text = false): array {
    if (!preg_match('~^(px|wp):(\d+)$~', $schluessel, $s)) return [$html, 0];
    $muster = $s[1] === 'px' ? "~images\.pexels\.com/photos/$s[2]/~" : "~\bwp-image-$s[2]\b~";
    $text = $mit_text ? (string) get_post_meta($neu, '_wp_attachment_image_alt', true) : '';
    $n = 0;
    $html = preg_replace_callback('~<img\b[^>]*>~', function ($m) use ($muster, $neu, $text, &$n) {
        if (!preg_match($muster, $m[0])) return $m[0];
        $n++;
        $t = preg_replace(['~\ssrcset="[^"]*"~', '~\s?\bwp-image-\d+\b~', '~\sclass="\s*"~'], '', $m[0]);
        $t = preg_replace_callback('~\ssrc="[^"]*"~', fn() => ' src="' . esc_url(wp_get_attachment_url($neu)) . '"', $t, 1);
        if ($text !== '') $t = preg_replace_callback('~\salt="[^"]+"~', fn() => ' alt="' . esc_attr($text) . '"', $t, 1);
        return str_contains($t, ' class="') ? str_replace(' class="', " class=\"wp-image-$neu ", $t) : str_replace('<img', "<img class=\"wp-image-$neu\"", $t);
    }, $html);
    return [$html, $n];
}

// Dasselbe Bild auf den anderen Seiten zählen oder tauschen
add_action('wp_ajax_hc_bild_ueberall', function () {
    $id = hc_pruefe_anfrage();
    $schluessel = sanitize_text_field(wp_unslash($_POST['alt'] ?? ''));
    $neu = absint($_POST['neu'] ?? 0);
    if (!wp_attachment_is_image($neu)) wp_send_json(['ok' => false, 'grund' => 'Das neue Bild fehlt in der Mediathek.'], 422);
    $seiten = 0;
    foreach (hc_seiten() as $s) {
        if ($s->ID === $id || !current_user_can('edit_post', $s->ID)) continue;
        [$html, $n] = hc_bild_ersetzen(hc_frisch($s->ID)->post_content, $schluessel, $neu, true);
        if (!$n) continue;
        if (!empty($_POST['tun']) && is_wp_error(hc_inhalt_schreiben($s->ID, $html))) continue;
        $seiten++;
    }
    wp_send_json(['ok' => true, 'seiten' => $seiten]);
});

// Im WordPress-Fenster „Seite bearbeiten“ ersetzt ein Hinweis das Textfeld, damit der Aufbau heil bleibt
add_filter('use_block_editor_for_post', fn($ja, $s) => hc_themeseite($s->ID) ? false : $ja, 10, 2);
add_action('load-post.php', function () {
    if (hc_themeseite(absint($_GET['post'] ?? $_POST['post_ID'] ?? 0))) remove_post_type_support('page', 'editor');
});
add_action('edit_form_after_title', function ($s) {
    if ($s->post_type !== 'page' || !hc_themeseite($s->ID)) return;
    echo '<div class="notice notice-info inline"><p><strong>Texte und Bilder dieser Seite ändern Sie direkt auf der Seite.</strong></p><p><a class="button button-primary button-hero" href="' . esc_url(hc_editorlink($s->ID)) . '">Texte &amp; Bilder bearbeiten</a>';
    $alt = wp_get_post_revisions($s->ID, ['numberposts' => 1]);
    if ($alt) echo ' <a class="button button-hero" href="' . esc_url(admin_url('revision.php?revision=' . reset($alt)->ID)) . '">Frühere Fassungen</a>';
    echo '</p></div>';
});

add_filter('page_row_actions', function ($a, $s) {
    if (!hc_themeseite($s->ID) || !current_user_can('edit_post', $s->ID) || $s->post_status === 'trash') return $a;
    $a['hc_bearbeiten'] = '<a href="' . esc_url(hc_editorlink($s->ID)) . '">Texte &amp; Bilder</a>';
    if (hc_typ($s->ID) === 'seite') $a['hc_kopie'] = '<a href="' . esc_url(wp_nonce_url(admin_url('admin.php?action=hc_duplizieren&post=' . $s->ID), 'hc_duplizieren_' . $s->ID)) . '">Duplizieren</a>';
    return $a;
}, 10, 2);

// Neue Leistung oder neuer Ort: vorhandene Seite als Entwurf kopieren
add_action('admin_action_hc_duplizieren', function () {
    $id = absint($_GET['post'] ?? 0);
    check_admin_referer("hc_duplizieren_$id");
    if (!current_user_can('edit_post', $id) || !current_user_can('edit_pages') || hc_typ($id) !== 'seite') wp_die('Keine Berechtigung.');
    $s = get_post($id);
    $neu = hc_ohne_kses(fn() => wp_insert_post(wp_slash(['post_type' => 'page', 'post_status' => 'draft', 'post_title' => $s->post_title . ' (Kopie)',
        'post_content' => $s->post_content, 'post_parent' => $s->post_parent, 'menu_order' => $s->menu_order + 1]), true));
    if (is_wp_error($neu)) wp_die(esc_html($neu->get_error_message()));
    foreach (['hc_typ', 'hc_vorwahl', 'hc_anliegen', 'hc_dienst', 'hc_ort'] as $k) {
        $w = (string) get_post_meta($id, $k, true);
        if ($w !== '') update_post_meta($neu, $k, wp_slash($w));
    }
    wp_safe_redirect(admin_url("post.php?post=$neu&action=edit"));
    exit;
});
