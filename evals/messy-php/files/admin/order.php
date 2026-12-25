<?php
include '../db.php';
if (empty($_SESSION['is_admin'])) { http_response_code(403); die('Forbidden'); }
$id = (int) $_GET['id'];
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['ship'])) {
    check_csrf();
    $db->prepare("UPDATE orders SET status = 'shipped' WHERE id = ? AND status = 'paid'")->execute([$id]);
    header('Location: order.php?id=' . $id); exit;
}
$s = $db->prepare('SELECT o.*, c.name AS customer FROM orders o JOIN customers c ON c.id = o.customer_id WHERE o.id = ?');
$s->execute([$id]);
$o = $s->fetch(PDO::FETCH_ASSOC);
if (!$o) die('Not found');
?>
<h1>Order #<?= h($o['id']) ?> (<?= h($o['customer']) ?>)</h1>
<p>Status: <?= h($o['status']) ?>, total <?= money(order_total($db, $o['id'])) ?></p>
<?php if ($o['status'] === 'paid'): ?>
<form method="post"><input type="hidden" name="csrf" value="<?= h(csrf_token()) ?>"><button name="ship">Mark shipped</button></form>
<?php endif ?>
