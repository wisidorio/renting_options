-- Creates tables inside the default database created by MYSQL_DATABASE
CREATE TABLE IF NOT EXISTS imoveis (
  id INT AUTO_INCREMENT PRIMARY KEY,
  link_acesso VARCHAR(512) NOT NULL UNIQUE,
  local VARCHAR(512) NOT NULL,
  area DOUBLE NULL,
  valor_aluguel DOUBLE NULL,
  valor_condominio DOUBLE NULL,
  valor_iptu DOUBLE NULL,
  valor_pacote DOUBLE NULL,
  latitude DOUBLE NOT NULL,
  longitude DOUBLE NOT NULL,
  distancia_local_desejado DOUBLE NULL,
  INDEX idx_link (link_acesso)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

