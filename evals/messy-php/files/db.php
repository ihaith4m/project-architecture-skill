<?php
session_start();
$db = new PDO('mysql:host=localhost;dbname=shop;charset=utf8mb4', 'shop', getenv('SHOP_DB_PASS'));
$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
include_once __DIR__ . '/functions.php';
