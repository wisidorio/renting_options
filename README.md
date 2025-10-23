# Busca Aluguel

Aplicação para organizar e comparar potenciais locais para locação com base em preço, área e distância até um local desejado. Inclui:

- Backend FastAPI + MySQL para cadastro e consulta de imóveis.
- Cálculo automático do `valor_pacote` (aluguel + condomínio + IPTU).
- Cálculo de `distancia_local_desejado` com fórmula de Haversine.
- Frontend (estático) com mapa (Leaflet) mostrando os pontos e as linhas até o local desejado, filtros e exportação CSV.

## Requisitos

- Python 3.10+
- MySQL 8+ (ou compatível)

## Instalação

Você pode optar por Docker (recomendado) ou MySQL instalado localmente.

### Opção A) Docker (rápida)

1) Copie `.env.example` para `.env` e ajuste `MYSQL_*` se necessário.

2) Suba o banco de dados:

   - Com Docker Desktop instalado, rode na raiz do projeto:
     `docker compose up -d`

   - Isso sobe:
     - `mysql:8.0` (porta `3306`), DB `${MYSQL_DB}` com charset `utf8mb4`.
     - Adminer (UI web) em `http://127.0.0.1:8080`.
     - As tabelas são criadas automaticamente via `docker/mysql/init/01-create-tables.sql`.

   - Porta ocupada (erro bind 3306):
     - Se já houver MySQL rodando no Windows (porta 3306 em uso), altere a porta do host no `.env`:
       - Abra `.env` e ajuste `MYSQL_PORT=3307` (ou outra livre), então rode `docker compose up -d`.
       - O backend usa `MYSQL_PORT` para conectar, então nenhum outro ajuste é necessário.
     - Alternativamente, pare o serviço local de MySQL e mantenha `MYSQL_PORT=3306`.

3) Acesse Adminer:

   - URL: `http://127.0.0.1:8080`
   - Sistema: `MySQL`
   - Servidor: `mysql` (nome do serviço Docker) ou `127.0.0.1`
   - Usuário: `${MYSQL_USER}`
   - Senha: `${MYSQL_PASSWORD}`
   - Base: `${MYSQL_DB}`

### Opção B) MySQL local (manual)

1) Instale o MySQL 8+ e crie a base:

   - Crie o schema (ajuste o nome se desejar):
     ```sql
     CREATE DATABASE IF NOT EXISTS busca_aluguel CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
     ```

2) Crie as tabelas:

   - Execute `sql/create_tables.sql` na base criada.

2. Configure as variáveis de ambiente copiando `.env.example` para `.env` e ajustando credenciais do MySQL e o local desejado.

3. Instale dependências do backend:

   ```bash
   cd backend
   pip install -r requirements.txt
   ```

4. Rode a API:

   ```bash
   uvicorn backend.app:app --reload
   ```

   API local em `http://127.0.0.1:8000`.

5. Abra o frontend:

   Basta abrir `frontend/index.html` no navegador. Ele consome a API na URL configurada em `frontend/assets/app.js` (por padrão `http://127.0.0.1:8000`).

## Banco de Dados (MySQL)

Tabela `imoveis` com os campos:

- `id` (PK)
- `link_acesso` (UNIQUE)
- `local`
- `area`
- `valor_aluguel`
- `valor_condominio`
- `valor_iptu`
- `valor_pacote` (calculado: aluguel + condomínio + IPTU)
- `latitude` (adicional)
- `longitude` (adicional)
- `distancia_local_desejado` (calculado com base no local desejado atual)

Observação: adicionei `latitude` e `longitude` para permitir cálculo de distância robusto e a visualização no mapa. Você pode fornecer as coordenadas ao cadastrar um imóvel. Caso prefira informar apenas o endereço, posso integrar geocodificação (Nominatim/Google) mediante chave e política de uso.

Se optar por Docker, os scripts de inicialização estão em `docker/mysql/init/`. A pasta `docker/mysql/data/` persiste os dados localmente.

## API

Base URL: `http://127.0.0.1:8000`

- `GET /health` — status.
- `GET /config/local_desejado` — retorna local desejado (nome, latitude, longitude).
- `PUT /config/local_desejado` — atualiza local desejado; body:
  ```json
  { "nome": "...", "latitude": -23.58, "longitude": -46.68, "recalcular_distancias": true }
  ```
  Se `recalcular_distancias=true`, recalcule as distâncias de todos os imóveis salvos.

- `POST /imoveis` — cadastra imóvel. Se `link_acesso` já existir, não insere e retorna 200 com detalhe `"Já existe"` e o registro.
  Body (exemplo):
  ```json
  {
    "link_acesso": "https://www.vivareal.com.br/...",
    "local": "Brooklin, São Paulo",
    "area": 46,
    "valor_aluguel": 2497,
    "valor_condominio": 500,
    "valor_iptu": 100,
    "latitude": -23.6100,
    "longitude": -46.6800
  }
  ```

- `GET /imoveis` — lista com filtros (query params):
  - `search` (texto em `local` ou `link_acesso`)
  - `min_area`, `max_area`
  - `min_valor_pacote`, `max_valor_pacote`
  - `max_distancia` (km)
  - `ids` (lista de IDs separados por vírgula)
  - `sort_by` (`valor_pacote|distancia_local_desejado|area`), `sort_order` (`asc|desc`)

- `POST /imoveis/recalcular_distancias` — recalcula distâncias de todos os imóveis com base no local desejado atual.

- `GET /export/csv` — exporta todos os imóveis filtráveis em CSV.

## Frontend (Mapa + Filtros)

- Mostra o local desejado e todos os imóveis como marcadores no mapa, com linhas ligando cada imóvel ao local desejado.
- Filtros por texto, área, valor pacote e distância, ordenação e seleção manual por checkbox.
- Link direto para o anúncio.
- Botões para atualizar o local desejado e recalcular as distâncias.
- Exportação CSV para análise externa (Excel/Sheets).

## Fluxos principais

1) Cadastrar um imóvel:
   - Você fornece o link do anúncio e os dados do imóvel, incluindo latitude/longitude.
   - A API calcula `valor_pacote` e `distancia_local_desejado` e salva.
   - Se o link já existe, a API retorna a mensagem "Já existe" e o registro.

2) Comparar no mapa:
   - Abra `frontend/index.html`, ajuste filtros e visualize as distâncias e os valores.

3) Mudar local desejado:
   - Altere em `frontend` os campos (nome/lat/lng) e clique em "Salvar". Opcionalmente, "Recalcular distâncias" para atualizar os registros salvos.

## Boas práticas adotadas

- Código organizado em camadas (schemas, models, services) para reuso e clareza.
- Tipagem e validação com Pydantic.
- Restrições no banco (chave única em `link_acesso`).
- CORS habilitado para consumir a API local do frontend estático.

## Próximos aprimoramentos (opcionais)

- Geocodificação automática de endereços (Nominatim/Google) — precisa de chave e política.
- Gráficos (preço x distância, R$/m²) no frontend.
- Sistema de tags/anotações por imóvel e favoritos.
- Autenticação básica para edição/remoção de imóveis.
- Migrations (Alembic) para versionamento do schema.

## Dúvidas pendentes

Para finalizar com a melhor experiência, confirme por favor:

1. Você prefere informar latitude/longitude de cada imóvel ao cadastrar, ou devo integrar geocodificação (por exemplo via Nominatim do OpenStreetMap ou Google Maps)? Se preferir geocodificação, tem preferência de provedor e já possui chave?
2. Deseja que eu parseie automaticamente os dados a partir do link (scraping)? Isso exige regras específicas por portal e pode quebrar se o site mudar, além de depender de acesso à internet.
3. Quer que eu adicione campos extras (ex.: quartos, vagas, mobília) e filtros correspondentes?
## Rodando no GitHub Codespaces

1) Migre o código para o repositório `github.com/wisidorio/renting_options` (veja "Migração via Git" abaixo).

2) Abra um Codespace a partir do repositório.

3) O Dev Container já sobe com MySQL como serviço. Copie `.env.codespaces` para `.env`:

   ```bash
   cp .env.codespaces .env
   ```

4) Instale as dependências (o Dev Container já executa `pip install -r backend/requirements.txt` no post-create, mas rode novamente se necessário):

   ```bash
   pip install -r backend/requirements.txt
   ```

5) Inicie a API (Vá no menu "Run and Debug" e escolha "FastAPI (Uvicorn)", ou rode):

   ```bash
   uvicorn backend.app:app --host 0.0.0.0 --port 8000 --reload
   ```

6) Acesse a API pelo port forwarding do Codespaces: URL mostrada pelo Codespaces para a porta 8000. Abra `frontend/index.html` usando a mesma base (ajuste `API_BASE` se necessário em `frontend/assets/app.js`).

Observação: o MySQL no Codespaces está no hostname `mysql` (já configurado em `.env.codespaces`).

## Migração via Git

Na pasta deste projeto local, com Git configurado:

```bash
git init
git branch -M main
git remote add origin https://github.com/wisidorio/renting_options.git
git add -A
git commit -m "Initial import (FastAPI + MySQL + Leaflet)"
git push -u origin main
```

Depois, crie um Codespace no repositório e siga a seção "Rodando no GitHub Codespaces".
