<?php
include '../db.php';
header('Content-Type: application/json');
$s = $db->prepare('SELECT id FROM customers WHERE api_key = ?');
$s->execute([$_SERVER['HTTP_X_API_KEY'] ?? '']);
$cid = (int) $s->fetchColumn();
if (!$cid) { http_response_code(401); echo json_encode(['error' => 'unauthorized']); exit; }
$action = $_GET['action'] ?? 'list';
if ($action === 'list') {
    $s = $db->prepare('SELECT id, status, created_at FROM orders WHERE customer_id = ? ORDER BY id DESC');
    $s->execute([$cid]);
    echo json_encode($s->fetchAll(PDO::FETCH_ASSOC));
} else {
    http_response_code(400);
    echo json_encode(['error' => 'unknown action']);
}
