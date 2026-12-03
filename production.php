<?php
declare(strict_types=1);

function requireOpenDay(PDO $db, ?string $day = null): void {
    $q=$db->prepare('SELECT 1 FROM day_closures WHERE day=?');
    $q->execute([$day ?? date('Y-m-d')]);
    if ($q->fetchColumn()) throw new DomainException('El día está cerrado; no se puede modificar su inventario ni sus ventas.');
}

// Invocado por api.php después de autenticar y validar CSRF.
function productionRoutes(PDO $db, string $path, string $method, array $body, array $user): void {
    if (!in_array($path,['production','production/close','reports/production-waste'],true)) return;
    requireUser($db,['Administrador']);
    if ($method==='GET' && $path==='production') {
        $q=$db->prepare('SELECT 1 FROM day_closures WHERE day=?');$q->execute([date('Y-m-d')]);
        respond(['day'=>date('Y-m-d'),'closed'=>(bool)$q->fetchColumn(),
            'data'=>$db->query('SELECT p.*,u.name AS user_name,pr.name AS product_name FROM production p JOIN users u ON u.id=p.user_id JOIN products pr ON pr.id=p.product_id ORDER BY p.id DESC LIMIT 100')->fetchAll()]);
    }
    if ($method==='GET' && $path==='reports/production-waste') {
        [$start,$end]=cleanDateRange();
        $q=$db->prepare("SELECT p.id,p.name,p.stock,
          COALESCE((SELECT SUM(quantity) FROM production WHERE product_id=p.id AND created_at BETWEEN :a AND :b),0) AS produced,
          COALESCE((SELECT SUM(si.quantity) FROM sale_items si JOIN sales s ON s.id=si.sale_id WHERE si.product_id=p.id AND s.status='completed' AND s.created_at BETWEEN :a AND :b),0) AS sold,
          COALESCE((SELECT SUM(quantity) FROM waste WHERE product_id=p.id AND day BETWEEN :d AND :e),0) AS wasted
          FROM products p ORDER BY p.name");
        $q->execute([':a'=>$start,':b'=>$end,':d'=>substr($start,0,10),':e'=>substr($end,0,10)]);
        respond(['data'=>$q->fetchAll()]);
    }
    if ($method!=='POST') return;
    if ($path==='production') {
        if (!isIntValue($body['product_id']??null,1,PHP_INT_MAX)||!isIntValue($body['quantity']??null,1,100000)) fail('Selecciona producto y cantidad positiva.');
    } elseif ($path==='production/close') {
        if (($body['confirm']??false)!==true) fail('Confirma el cierre y la merma de todas las existencias.');
    } else return;
    $db->exec('BEGIN IMMEDIATE');
    try {
        requireOpenDay($db);
        $now=date('Y-m-d H:i:s');
        if ($path==='production') {
            $q=$db->prepare('UPDATE products SET stock=stock+? WHERE id=? AND active=1 AND stock+?<=100000');
            $q->execute([$body['quantity'],$body['product_id'],$body['quantity']]);
            if (!$q->rowCount()) throw new DomainException('Producto no disponible o existencia mayor al límite.');
            $db->prepare('INSERT INTO production(product_id,user_id,quantity,created_at) VALUES(?,?,?,?)')->execute([$body['product_id'],$user['id'],$body['quantity'],$now]);
            $id=(int)$db->lastInsertId();
            $db->prepare("INSERT INTO inventory_movements(product_id,user_id,type,quantity,reason,created_at) VALUES(?,?,'entrada',?,'Producción diaria',?)")->execute([$body['product_id'],$user['id'],$body['quantity'],$now]);
            audit($db,'produce','production',$id,$body);
            $db->exec('COMMIT');respond(['id'=>$id],201);
        }
        // Todos los panes se consideran perecederos. Incluye existencias iniciales y productos desactivados.
        $day=date('Y-m-d');$rows=$db->query('SELECT id,stock FROM products WHERE stock>0')->fetchAll();
        $db->prepare('INSERT INTO day_closures(day,user_id,created_at) VALUES(?,?,?)')->execute([$day,$user['id'],$now]);
        foreach ($rows as $row) {
            $db->prepare('INSERT INTO waste(day,product_id,quantity) VALUES(?,?,?)')->execute([$day,$row['id'],$row['stock']]);
            $db->prepare("INSERT INTO inventory_movements(product_id,user_id,type,quantity,reason,created_at) VALUES(?,?,'ajuste',?,'Merma por cierre diario',?)")->execute([$row['id'],$user['id'],-$row['stock'],$now]);
            $db->prepare('UPDATE products SET stock=0 WHERE id=?')->execute([$row['id']]);
        }
        audit($db,'close','day_closures',null,['day'=>$day,'products'=>count($rows)]);
        $db->exec('COMMIT');respond(['ok'=>true,'day'=>$day]);
    } catch (Throwable $e) { rollbackTransaction($db); throw $e; }
}
