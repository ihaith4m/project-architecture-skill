<?php
include 'db.php';
$cid = current_customer_id();
if (!$cid || empty($_SESSION['cart'])) { header('Location: index.php'); exit; }
check_csrf();
$db->beginTransaction();
$db->prepare("INSERT INTO orders (customer_id, status, created_at) VALUES (?, 'new', NOW())")->execute([$cid]);
$oid = $db->lastInsertId();
foreach ($_SESSION['cart'] as $pid => $qty) {
    $p = $db->prepare('SELECT price_cents FROM products WHERE id = ?'); $p->execute([$pid]);
    $db->prepare('INSERT INTO order_items (order_id, product_id, qty, price_cents) VALUES (?, ?, ?, ?)')->execute([$oid, $pid, $qty, $p->fetchColumn()]);
    $db->prepare('UPDATE products SET stock = stock - ? WHERE id = ?')->execute([$qty, $pid]);
}
$db->commit();
unset($_SESSION['cart']);
header('Location: order.php?id=' . $oid);
