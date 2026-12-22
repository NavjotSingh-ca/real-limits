<?php
header('Content-Type: application/json');
$depth = 0; $p = $_POST['d'] ?? null; while (is_array($p)) { $depth++; $p = reset($p); }
echo json_encode(['size' => strlen($_POST['a'] ?? ''), 'keys' => count($_POST), 'files' => count($_FILES), 'file' => $_FILES['f']['size'] ?? 0, 'code' => $_FILES['f']['error'] ?? 0, 'depth' => $depth]);
