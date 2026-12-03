-- Ejecutar después de schema.sql en una BD nueva. No crea credenciales.
INSERT OR IGNORE INTO roles(name,description) VALUES
('Administrador','Administra el sistema'),('Cajero','Registra ventas');
INSERT OR IGNORE INTO categories(name) VALUES ('Pan dulce'),('Pan salado'),('Especialidades'),('Galletas');
INSERT OR IGNORE INTO products(name,category,category_id,code,price_cents,stock,minimum_stock,icon) VALUES
('Concha de vainilla','Pan dulce',(SELECT id FROM categories WHERE name='Pan dulce'),'PAN-0001',1400,36,5,'🌼'),
('Concha de chocolate','Pan dulce',(SELECT id FROM categories WHERE name='Pan dulce'),'PAN-0002',1500,28,5,'🍫'),
('Croissant de mantequilla','Especialidades',(SELECT id FROM categories WHERE name='Especialidades'),'PAN-0003',2800,18,4,'🥐'),
('Bolillo tradicional','Pan salado',(SELECT id FROM categories WHERE name='Pan salado'),'PAN-0004',600,65,10,'🥖'),
('Dona de chocolate','Pan dulce',(SELECT id FROM categories WHERE name='Pan dulce'),'PAN-0005',1800,24,5,'🍩'),
('Rol de canela','Especialidades',(SELECT id FROM categories WHERE name='Especialidades'),'PAN-0006',3200,16,4,'🌀'),
('Galleta de mantequilla','Galletas',(SELECT id FROM categories WHERE name='Galletas'),'PAN-0007',1200,40,8,'🍪'),
('Baguette artesanal','Pan salado',(SELECT id FROM categories WHERE name='Pan salado'),'PAN-0008',3500,12,3,'🥖');
