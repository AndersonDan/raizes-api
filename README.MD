# Raízes do Nordeste — API REST

API REST desenvolvida em **Python com FastAPI** para o Projeto Multidisciplinar da UNINTER — Trilha Back-End.

O sistema tem como objetivo gerenciar operações de uma rede de lanchonetes, incluindo usuários, produtos, unidades, controle de estoque, pedidos e pagamentos.

A aplicação utiliza autenticação por JWT, controle de permissões por perfil de usuário e persistência de dados com SQLAlchemy e SQLite.

---

## 1. Tecnologias

- Python
- FastAPI
- SQLAlchemy
- SQLite
- JWT (JSON Web Token)
- Pydantic
- Swagger / OpenAPI
- Postman

---

## 2. Requisitos

Para executar o projeto, é necessário ter instalado:

- Python;
- pip;
- Git (opcional, para clonar o repositório);
- Postman (opcional, para testar os endpoints).

---

## 3. Banco de Dados

O projeto utiliza o banco de dados SQLite, com o arquivo `raizes.db`.

A persistência é realizada por meio do SQLAlchemy, responsável pelo mapeamento entre as classes Python e as tabelas do banco de dados.

### Entidades principais

O sistema possui as seguintes entidades:

- `Unidade`: representa as unidades da rede;
- `Produto`: armazena os produtos disponíveis;
- `Estoque`: controla a quantidade de cada produto por unidade;
- `Usuario`: armazena os usuários e seus perfis de acesso;
- `Pedido`: registra os pedidos realizados;
- `ItemPedido`: armazena os produtos e quantidades de cada pedido;
- `Pagamento`: registra as informações e os resultados dos pagamentos;
- `Auditoria`: registra ações realizadas no sistema.

As tabelas possuem chaves primárias e estrangeiras para manter a integridade dos relacionamentos.

Também são utilizadas restrições para impedir quantidades negativas no estoque e quantidades inválidas nos itens dos pedidos.

---

## 4. Como Executar

Clone o repositório:

```bash
git clone https://github.com/AndersonDan/raizes-api
```

Entre na pasta do projeto:

```bash
cd raizes_api
```

Crie o ambiente virtual:

```bash
python -m venv .venv
```

Ative o ambiente virtual no Windows pelo CMD:

```cmd
.venv\Scripts\activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

Inicie a aplicação:

```bash
uvicorn app.main:app --reload
```

Após a inicialização, a API estará disponível localmente em:

```text
http://127.0.0.1:8000
```

---

## 5. Autenticação e Segurança

A API utiliza autenticação baseada em JWT (JSON Web Token).

O fluxo de autenticação consiste em:

1. Realizar o login com as credenciais cadastradas;
2. Receber o token de autenticação;
3. Utilizar o token nas requisições que exigem autenticação;
4. Verificar as permissões de acordo com o perfil do usuário.

O token deve ser enviado no cabeçalho HTTP:

```http
Authorization: Bearer SEU_TOKEN
```

O sistema utiliza perfis de acesso para controlar as operações permitidas aos usuários.

---

## 6. Principais Funcionalidades

A API contempla operações relacionadas a:

- Gerenciamento de usuários e autenticação;
- Cadastro e consulta de produtos;
- Gerenciamento de unidades;
- Controle de estoque por unidade;
- Registro de movimentações de estoque;
- Criação e consulta de pedidos;
- Associação de produtos aos pedidos;
- Processamento de pagamentos simulado;
- Controle de status dos pedidos;
- Registro de ações para auditoria.

---

## 7. Validações e Regras de Negócio

A aplicação utiliza modelos de validação para verificar os dados recebidos nas requisições.

Entre as regras implementadas estão:

- Validação dos dados de entrada;
- Verificação de autenticação e autorização;
- Controle de quantidade disponível em estoque;
- Impedimento de quantidades negativas;
- Validação dos itens associados aos pedidos;
- Verificação das informações necessárias ao processamento de pagamentos.

As respostas da API utilizam códigos HTTP para indicar o resultado das operações, incluindo situações de sucesso, falhas de validação, ausência de autenticação e recursos não encontrados.

---

## 8. Documentação Swagger

A documentação interativa é disponibilizada automaticamente pelo FastAPI.

Com a aplicação em execução, pode ser acessada em:

```text
http://127.0.0.1:8000/docs
```

A documentação alternativa está disponível em:

```text
http://127.0.0.1:8000/redoc
```

A especificação OpenAPI pode ser consultada em:

```text
http://127.0.0.1:8000/openapi.json
```

---

## 9. Testes

Os testes manuais dos endpoints podem ser realizados utilizando o Postman.

A coleção do projeto permite organizar as requisições e verificar os comportamentos da API.

Os cenários de teste devem contemplar operações válidas e inválidas, incluindo:

- Autenticação;
- Autorização;
- Cadastro e consulta de registros;
- Criação de pedidos;
- Validação de estoque;
- Processamento de pagamentos;
- Atualização de status;
- Tratamento de erros e recursos inexistentes.

---

## 10. Estrutura do Projeto

O projeto utiliza uma organização em módulos, separando as responsabilidades da aplicação.

A estrutura contempla componentes relacionados a:

- Rotas e endpoints da API;
- Modelos de dados;
- Validação de requisições e respostas;
- Regras de negócio;
- Persistência;
- Autenticação e autorização;
- Tratamento de exceções;
- Enumerações do sistema.

Essa organização facilita a manutenção, a compreensão e a evolução da aplicação.

---

## 11. Considerações Finais

O projeto busca aplicar conceitos de desenvolvimento Back-End por meio da construção de uma API REST, utilizando autenticação, persistência de dados, validação de informações e regras de negócio.

A solução foi desenvolvida como parte do Projeto Multidisciplinar da UNINTER, com foco na aplicação prática dos conhecimentos da trilha Back-End.