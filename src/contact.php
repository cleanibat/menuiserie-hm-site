<?php
// Formulaire de devis Menuiserie HM — formulaire HTML classique, aucun service tiers.
// 1) sauvegarde CSV hors du dossier public, 2) e-mail avec photos jointes, 3) redirection vers /merci/.
// En cas de problème, retour sur la page d'origine avec ?erreur=… (message affiché au-dessus du formulaire).
// Test sans déranger le client : ajouter ?test=1 à l'action du formulaire → e-mail envoyé à Aymeric seulement.
date_default_timezone_set('Europe/Brussels');

$DEST     = 'hugo@menuiserie-hm.be';                     // boîte d'Hugo (MX OVH)
$COPIE    = 'aymeric@cleanibat.fr';                      // copie, envoyée dans un message séparé
$FROM_ADR = 'no-reply@menuiserie-hm.be';                 // SPF du domaine = include:mx.ovh.com, le site est hébergé chez OVH
$FROM     = 'Site Menuiserie HM <' . $FROM_ADR . '>';
$SUBJECT  = 'Demande de devis - ';
$CSV      = dirname($_SERVER['DOCUMENT_ROOT']) . '/leads_menuiserie_hm.csv';
$THANKS   = '/merci/';
$MAX_FILES = 5; $MAX_FILE = 8 * 1024 * 1024; $MAX_TOTAL = 15 * 1024 * 1024;
$TEST = isset($_GET['test']);
if ($TEST) { $DEST = 'aymeric@cleanibat.fr'; $COPIE = ''; $SUBJECT = '[TEST] ' . $SUBJECT; }

function back($code) {
  $ref = $_SERVER['HTTP_REFERER'] ?? '';
  $path = '/';
  if ($ref && parse_url($ref, PHP_URL_HOST) === ($_SERVER['HTTP_HOST'] ?? '')) $path = parse_url($ref, PHP_URL_PATH) ?: '/';
  header('Location: ' . $path . '?erreur=' . $code . '#devis'); exit;
}
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { header('Location: /'); exit; }
if (empty($_POST) && (int)($_SERVER['CONTENT_LENGTH'] ?? 0) > 0) back('taille');
// Anti-robots : champ piège rempli, ou envoi en moins de 2,5 s après l'ouverture de la page
if (!empty($_POST['website'])) { header('Location: ' . $THANKS); exit; }
$t = $_POST['_t'] ?? '';
if (ctype_digit($t)) { $dt = (int)(microtime(true) * 1000) - (int)$t; if ($dt >= 0 && $dt < 2500) { header('Location: ' . $THANKS); exit; } }

function v($k, $max = 200) {
  if (!isset($_POST[$k])) return '';
  $x = is_array($_POST[$k]) ? implode(', ', $_POST[$k]) : $_POST[$k];
  return mb_substr(trim(strip_tags($x)), 0, $max);
}
$projet = v('Projet'); $budget = v('Budget', 60); $ville = v('Commune'); $delai = v('Délai', 60);
$nom = v('Nom'); $tel = v('Téléphone', 40); $email = v('Email'); $msg = v('Message', 4000); $src = v('Source', 120);
$gclid = v('gclid', 200); $utm = v('utm', 300);
// Page architectes et professionnels : société et activité ajoutées en tête du message
$soc = v('Société'); $metier = v('Métier', 80);
if ($soc !== '' || $metier !== '') $msg = trim("Activité : $metier\nSociété  : $soc\n\n" . $msg);

if ($nom === '' || strlen(preg_replace('/\D/', '', $tel)) < 9) back('formulaire');
if ($email !== '' && !filter_var($email, FILTER_VALIDATE_EMAIL)) $email = '';

// 1) Sauvegarde avant tout envoi (cellules neutralisées contre les formules Excel)
function cell($x) { $x = str_replace(["\r", "\n"], ' ', $x); return preg_match('/^[=+\-@\t]/', $x) ? "'" . $x : $x; }
$fh = @fopen($CSV, 'a');
if ($fh) {
  flock($fh, LOCK_EX);
  if (filesize($CSV) === 0) fputcsv($fh, ['date','nom','telephone','email','commune','projet','budget','delai','message','page','gclid','utm','ip'], ';');
  fputcsv($fh, array_map('cell', [date('Y-m-d H:i:s'), $nom, $tel, $email, $ville, $projet, $budget, $delai, $msg, $src, $gclid, $utm, $_SERVER['REMOTE_ADDR'] ?? '']), ';');
  flock($fh, LOCK_UN); fclose($fh); @chmod($CSV, 0600);
} else {
  error_log('menuiserie-hm contact.php : CSV non accessible ' . $CSV);
}

// 2) CRM du client (Make → Google Sheet), sans bloquer le visiteur. Clé et adresse dans agence_menuiserie-hm.json,
//    déposé hors du dossier public, jamais dans le dépôt. Fichier absent = étape ignorée.
$cfg = @json_decode((string)@file_get_contents(dirname($_SERVER['DOCUMENT_ROOT']) . '/agence_menuiserie-hm.json'), true);
if (is_array($cfg) && !empty($cfg['make_url']) && function_exists('curl_init')) {
  $detail = trim(($budget ? "Budget : $budget. " : '') . ($delai ? "Délai : $delai. " : '') . str_replace(["\r", "\n"], ' ', $msg));
  $lead = ['client' => $cfg['client'] ?? '', 'cle' => $cfg['cle'] ?? '', 'nom' => ($TEST ? 'TEST ' : '') . $nom, 'telephone' => $tel, 'email' => $email,
    'localite' => $ville, 'besoin' => $projet, 'message' => $detail, 'source' => $gclid ? 'Google Ads' : 'Site',
    'campagne' => trim($src . ($utm ? " ($utm)" : '')), 'gclid' => $gclid, 'id' => 'site-' . date('YmdHis') . '-' . substr(md5($email . $tel), 0, 6)];
  $ch = curl_init($cfg['make_url']);
  curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_RETURNTRANSFER => true, CURLOPT_CONNECTTIMEOUT => 2, CURLOPT_TIMEOUT => 4,
    CURLOPT_HTTPHEADER => ['Content-Type: application/json'], CURLOPT_POSTFIELDS => json_encode($lead, JSON_UNESCAPED_UNICODE)]);
  @curl_exec($ch); curl_close($ch);
}

// 3) Pièces jointes (images ou PDF, 5 au plus, 15 Mo au total)
$parts = ''; $skipped = 0; $total = 0; $n = 0; $boundary = 'bt' . md5(uniqid('', true));
if (!empty($_FILES['photos']['name'][0])) {
  foreach ($_FILES['photos']['tmp_name'] as $i => $tmp) {
    $size = (int)$_FILES['photos']['size'][$i];
    if ($_FILES['photos']['error'][$i] !== UPLOAD_ERR_OK || !is_uploaded_file($tmp)) { if ($_FILES['photos']['error'][$i] !== UPLOAD_ERR_NO_FILE) $skipped++; continue; }
    $type = function_exists('mime_content_type') ? mime_content_type($tmp) : '';
    if ($n >= $MAX_FILES || $size > $MAX_FILE || $total + $size > $MAX_TOTAL || !in_array($type, ['image/jpeg','image/png','image/webp','image/heic','image/heif','application/pdf'], true)) { $skipped++; continue; }
    $name = preg_replace('/[^A-Za-z0-9._-]/', '_', basename($_FILES['photos']['name'][$i]));
    $parts .= "--$boundary\r\nContent-Type: $type; name=\"$name\"\r\nContent-Transfer-Encoding: base64\r\nContent-Disposition: attachment; filename=\"$name\"\r\n\r\n" . chunk_split(base64_encode(file_get_contents($tmp))) . "\r\n";
    $total += $size; $n++;
  }
}

// 4) E-mail
$body = "Nouvelle demande de devis depuis le site\n\n"
      . "Nom        : $nom\nTéléphone  : $tel\nE-mail     : $email\nCommune    : $ville\n"
      . "Projet     : $projet\nBudget     : $budget\nDélai      : $delai\nPage       : $src\n"
      . "Origine    : " . ($gclid ? 'Google Ads' : ($utm ?: 'site web')) . "\n"
      . "Fichiers   : $n joint(s)" . ($skipped ? ", $skipped non joint(s) (trop lourds ou format refusé)" : '') . "\n\nMessage :\n$msg\n";
// Reply-To toujours présent : sans lui, les messages n'arrivaient pas (constaté le 23/12/2026 chez OVH)
$headers = "From: $FROM\r\nReply-To: " . ($email ?: $FROM_ADR) . "\r\n" . "MIME-Version: 1.0\r\nContent-Type: multipart/mixed; boundary=\"$boundary\"\r\n";
$mail = "--$boundary\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: 8bit\r\n\r\n$body\r\n" . $parts . "--$boundary--";
$subject = '=?UTF-8?B?' . base64_encode($SUBJECT . ($projet ? "$projet - " : '') . ($budget ? "$budget - " : '') . $nom . ($ville ? " ($ville)" : '')) . '?=';
$sent = @mail($DEST, $subject, $mail, $headers, '-f' . $FROM_ADR);
$copie = $COPIE ? @mail($COPIE, $subject, $mail, $headers, '-f' . $FROM_ADR) : null;
// Journal privé : ce que le serveur a répondu pour chaque envoi (aucune donnée du visiteur)
@file_put_contents(dirname($_SERVER['DOCUMENT_ROOT']) . '/envois_menuiserie_hm.log', date('Y-m-d H:i:s') . ' ' . $DEST . '=' . ($sent ? 'ok' : 'ECHEC') . ($COPIE ? ' copie=' . ($copie ? 'ok' : 'ECHEC') : '') . "\n", FILE_APPEND | LOCK_EX);
if (!$sent) { error_log('menuiserie-hm contact.php : échec mail() pour ' . $nom . ' ' . $tel); if (!$fh) back('envoi'); }

header('Location: ' . $THANKS . '?src=' . rawurlencode($src));
