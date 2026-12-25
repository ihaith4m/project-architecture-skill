<?php
include 'db.php';
$cid = current_customer_id();
if (!$cid) { header('Location: login.php'); exit; }
$s = $db->prepare('SELECT * FROM orders WHERE id = ? AND customer_id = ?');
$s->execute([(int) $_GET['id'], $cid]);
$order = $s->fetch(PDO::FETCH_ASSOC);
if (!$order) { http_response_code(404); die('Not found'); }
$items = $db->prepare('SELECT i.*, p.name FROM order_items i JOIN products p ON p.id = i.product_id WHERE i.order_id = ?');
$items->execute([$order['id']]);
?>
<h1>Order #<?= h($order['id']) ?></h1>
<p>Status: <?= h($order['status']) ?></p>
<ul>
<?php foreach ($items as $i): ?>
  <li><?= h($i['name']) ?> x <?= h($i['qty']) ?> - <?= money($i['qty'] * $i['price_cents']) ?></li>
<?php endforeach ?>
</ul>
<p>Total: <?= money(order_total($db, $order['id'])) ?></p>
