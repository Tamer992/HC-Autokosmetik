#!/bin/bash
# Auf dem Homeserver: Theme-ZIP aus ~/work/hc-wp in das Test-WordPress (Port 8089) einspielen.
# „neu“ leert vorher die Testseiten und legt die Inhalte frisch an.
set -e
cd ~/work/hc-wp
W="php $HOME/work/ankatec-wp/wp-cli.phar --path=wp"
mkdir -p entpackt
python3 -c "import zipfile,glob; zipfile.ZipFile(sorted(glob.glob('hc-autokosmetik-theme-*.zip'))[-1]).extractall('entpackt')"
rsync -a --delete entpackt/hc-autokosmetik/ wp/wp-content/themes/hc-autokosmetik/
$W theme activate hc-autokosmetik --quiet
if [ "$1" = neu ]; then
  $W site empty --uploads --yes --quiet
  $W option delete hc hc_importiert --quiet 2>/dev/null || true
  $W eval 'wp_set_current_user(1); echo json_encode(hc_importieren(), JSON_UNESCAPED_UNICODE), PHP_EOL;'
fi
pgrep -f "php -S 127.0.0.1:8089" >/dev/null || PHP_CLI_SERVER_WORKERS=4 setsid -f php -d upload_max_filesize=64M -d post_max_size=128M -S 127.0.0.1:8089 -t wp router.php > server.log 2>&1 < /dev/null
