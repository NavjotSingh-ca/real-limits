<?php
$in = fopen('php://input', 'rb'); $got = 0; while (!feof($in)) $got += strlen(fread($in, 1 << 20));
$h = getallheaders(); $pad = 0; $n = 0; $x = 0;
foreach ($h as $k => $v) { $k = strtolower($k); if (str_starts_with($k, 'x-pad')) $pad += strlen($v); if (str_starts_with($k, 'x-n')) $n++; if ($k === 'x-test') $x = strlen($v); }
header('Content-Type: application/json'); $o = json_encode(['url' => strlen($_SERVER['REQUEST_URI']), 'x' => $x, 'pad' => $pad, 'n' => $n, 'body' => $got]); header('Content-Length: ' . strlen($o)); echo $o;
