<?php
function h($s) { return htmlspecialchars((string) $s, ENT_QUOTES, 'UTF-8'); }

function money($cents) { return number_format($cents / 100, 2); }

function current_customer_id() { return isset($_SESSION['customer_id']) ? (int) $_SESSION['customer_id'] : 0; }

function csrf_token() {
    if (empty($_SESSION['csrf'])) $_SESSION['csrf'] = bin2hex(random_bytes(16));
    return $_SESSION['csrf'];
}

function check_csrf() {
    if (!isset($_POST['csrf']) || !hash_equals(csrf_token(), $_POST['csrf'])) { http_response_code(400); die('Bad token'); }
}

function order_total($db, $order_id) {
    $s = $db->prepare('SELECT SUM(qty * price_cents) FROM order_items WHERE order_id = ?');
    $s->execute([$order_id]);
    return (int) $s->fetchColumn();
}
