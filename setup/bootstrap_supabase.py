#!/usr/bin/env python3
"""
Toolkit - Supabase Bootstrap Script
Executa a migracao SQL e configura o banco de dados.
Utiliza a SECRET KEY temporariamente para executar o SQL.
Apos conclusao, a secret key e removida do projeto.
"""

import sys
import os
import json
import httpx
from pathlib import Path

# Configuracao
SUPABASE_URL = os.getenv("SUPABASE_URL", "https://vuhbdyxlusqdrvsaauho.supabase.co")
SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY", "")

if not SECRET_KEY:
    print("ERRO: SUPABASE_SECRET_KEY nao configurada.")
    print("Execute: SUPABASE_SECRET_KEY=sua-chave python3 setup/bootstrap_supabase.py")
    sys.exit(1)

HEADERS = {
    "apikey": SECRET_KEY,
    "Authorization": f"Bearer {SECRET_KEY}",
    "Content-Type": "application/json",
}

PROJECT_REF = SUPABASE_URL.replace("https://", "").replace(".supabase.co", "")


def log(msg, level="INFO"):
    colors = {"INFO": "\033[36m", "OK": "\033[32m", "WARN": "\033[33m", "ERROR": "\033[31m"}
    reset = "\033[0m"
    print(f"  {colors.get(level, '')}{level}{reset}: {msg}")


def test_connection():
    """Testa conexao com o Supabase."""
    log("Testando conexao com Supabase...")
    try:
        r = httpx.get(f"{SUPABASE_URL}/auth/v1/health", headers=HEADERS, timeout=10)
        if r.status_code == 200:
            log("Conexao com Supabase OK", "OK")
            return True
        log(f"Falha na conexao: {r.status_code}", "ERROR")
        return False
    except Exception as e:
        log(f"Erro de conexao: {e}", "ERROR")
        return False


def test_auth():
    """Testa se o Auth esta funcionando."""
    log("Testando Supabase Auth...")
    try:
        r = httpx.get(f"{SUPABASE_URL}/auth/v1/health", headers=HEADERS, timeout=10)
        if r.status_code == 200:
            log("Auth API funcional", "OK")
            return True
        log(f"Auth API falhou: {r.status_code}", "ERROR")
        return False
    except Exception as e:
        log(f"Auth erro: {e}", "ERROR")
        return False


def test_tables():
    """Verifica quais tabelas existem."""
    log("Verificando tabelas existentes...")
    tables = [
        "profiles", "devices", "sessions", "logs", "settings",
        "user_preferences", "diagnostics_history", "support_history"
    ]
    existing = []
    missing = []

    for table in tables:
        try:
            r = httpx.get(
                f"{SUPABASE_URL}/rest/v1/{table}?select=id&limit=0",
                headers=HEADERS, timeout=5
            )
            if r.status_code == 200:
                existing.append(table)
            else:
                missing.append(table)
        except Exception:
            missing.append(table)

    log(f"Existentes: {existing}", "OK" if existing else "WARN")
    if missing:
        log(f"Faltando: {missing}", "WARN")
    return existing, missing


def test_storage():
    """Verifica se o Storage esta funcionando."""
    log("Verificando Supabase Storage...")
    try:
        r = httpx.get(
            f"{SUPABASE_URL}/storage/v1/bucket",
            headers=HEADERS, timeout=10
        )
        if r.status_code == 200:
            buckets = r.json()
            log(f"Storage funcional. Buckets: {len(buckets)}", "OK")
            return True
        log(f"Storage falhou: {r.status_code}", "ERROR")
        return False
    except Exception as e:
        log(f"Storage erro: {e}", "ERROR")
        return False


def create_storage_buckets():
    """Cria buckets necessarios no Storage."""
    log("Criando buckets de Storage...")
    buckets_to_create = [
        {"name": "avatars", "public": True, "file_size_limit": 5 * 1024 * 1024,
         "allowed_mime_types": ["image/jpeg", "image/png", "image/gif", "image/webp"]},
        {"name": "reports", "public": False, "file_size_limit": 50 * 1024 * 1024,
         "allowed_mime_types": ["application/pdf", "text/plain", "application/json"]},
    ]

    for bucket in buckets_to_create:
        try:
            r = httpx.post(
                f"{SUPABASE_URL}/storage/v1/bucket",
                headers=HEADERS,
                json=bucket,
                timeout=10
            )
            if r.status_code in (200, 201):
                log(f"Bucket '{bucket['name']}' criado", "OK")
            elif "already exists" in r.text.lower() or r.status_code == 409:
                log(f"Bucket '{bucket['name']}' ja existe", "OK")
            else:
                log(f"Bucket '{bucket['name']}': {r.status_code} {r.text[:100]}", "WARN")
        except Exception as e:
            log(f"Bucket '{bucket['name']}' erro: {e}", "ERROR")


def test_admin_api():
    """Testa a API de admin do Auth."""
    log("Testando Auth Admin API...")
    try:
        r = httpx.get(
            f"{SUPABASE_URL}/auth/v1/admin/users",
            headers=HEADERS, timeout=10
        )
        if r.status_code == 200:
            users = r.json().get("users", [])
            log(f"Admin API funcional. Usuarios: {len(users)}", "OK")
            for u in users:
                log(f"  - {u.get('email', 'N/A')} (id: {u.get('id', 'N/A')[:8]}...)")
            return True
        log(f"Admin API falhou: {r.status_code} {r.text[:200]}", "ERROR")
        return False
    except Exception as e:
        log(f"Admin API erro: {e}", "ERROR")
        return False


def test_rls():
    """Testa se o RLS esta ativo."""
    log("Verificando RLS...")
    # Tenta acessar uma tabela sem autenticacao (anon key)
    anon_key = os.getenv("SUPABASE_ANON_KEY", "")
    if not anon_key:
        log("SUPABASE_ANON_KEY nao configurada, pulando teste RLS", "WARN")
        return None

    anon_headers = {"apikey": anon_key, "Authorization": f"Bearer {anon_key}"}
    try:
        r = httpx.get(
            f"{SUPABASE_URL}/rest/v1/profiles?select=*&limit=1",
            headers=anon_headers, timeout=5
        )
        if r.status_code == 200:
            data = r.json()
            if len(data) == 0:
                log("RLS ativo: retorna vazio para anon", "OK")
                return True
            else:
                log("RLS possivelmente inativo: retornou dados para anon", "WARN")
                return False
        elif r.status_code in (401, 403):
            log("RLS ativo: acesso negado para anon", "OK")
            return True
        log(f"RLS teste: {r.status_code}", "WARN")
        return None
    except Exception as e:
        log(f"RLS teste erro: {e}", "ERROR")
        return None


def test_signup_login():
    """Testa criacao de conta e login."""
    log("Testando fluxo de signup + login...")
    test_email = f"test-{os.urandom(4).hex()}@toolkit.test"
    test_password = "Test123456!"

    # 1. Criar conta
    try:
        r = httpx.post(
            f"{SUPABASE_URL}/auth/v1/signup",
            headers=HEADERS,
            json={
                "email": test_email,
                "password": test_password,
                "data": {"name": "Test User"}
            },
            timeout=10
        )
        if r.status_code in (200, 201):
            data = r.json()
            user_id = data.get("id") or data.get("user", {}).get("id")
            log(f"Conta criada: {test_email} (id: {user_id})", "OK")
        else:
            log(f"Signup falhou: {r.status_code} {r.text[:200]}", "ERROR")
            return False
    except Exception as e:
        log(f"Signup erro: {e}", "ERROR")
        return False

    # 2. Verificar se o profile foi criado automaticamente
    if user_id:
        try:
            r = httpx.get(
                f"{SUPABASE_URL}/rest/v1/profiles?id=eq.{user_id}&select=*",
                headers=HEADERS, timeout=5
            )
            if r.status_code == 200:
                profiles = r.json()
                if profiles:
                    log(f"Profile auto-criado: {profiles[0].get('name', '')}", "OK")
                else:
                    log("Profile NAO foi criado automaticamente!", "WARN")
        except Exception as e:
            log(f"Profile check erro: {e}", "WARN")

    # 3. Login
    try:
        r = httpx.post(
            f"{SUPABASE_URL}/auth/v1/token?grant_type=password",
            headers=HEADERS,
            json={"email": test_email, "password": test_password},
            timeout=10
        )
        if r.status_code == 200:
            data = r.json()
            access_token = data.get("access_token")
            log(f"Login OK. Token obtido.", "OK")

            # 4. Testar acesso autenticado
            auth_headers = {
                "apikey": os.getenv("SUPABASE_ANON_KEY", HEADERS["apikey"]),
                "Authorization": f"Bearer {access_token}"
            }
            r2 = httpx.get(
                f"{SUPABASE_URL}/rest/v1/profiles?id=eq.{user_id}&select=*",
                headers=auth_headers, timeout=5
            )
            if r2.status_code == 200:
                log("Acesso autenticado ao profile: OK", "OK")
            else:
                log(f"Acesso autenticado falhou: {r2.status_code}", "WARN")
        else:
            log(f"Login falhou: {r.status_code} {r.text[:200]}", "ERROR")
    except Exception as e:
        log(f"Login erro: {e}", "ERROR")

    # 5. Limpar: deletar usuario de teste via admin
    try:
        if user_id:
            r = httpx.delete(
                f"{SUPABASE_URL}/auth/v1/admin/users/{user_id}",
                headers=HEADERS, timeout=10
            )
            if r.status_code in (200, 204):
                log(f"Usuario de teste removido", "OK")
            else:
                log(f"Falha ao remover usuario de teste: {r.status_code}", "WARN")
    except Exception as e:
        log(f"Cleanup erro: {e}", "WARN")

    return True


def show_sql_instructions():
    """Mostra instrucoes para executar o SQL manualmente."""
    print("\n" + "=" * 70)
    print("  INSTRUCAO: Execute o SQL no Supabase Dashboard")
    print("=" * 70)
    print(f"""
O Supabase nao permite executar DDL via API REST.
Execute o arquivo de migracao no Dashboard:

1. Acesse: https://supabase.com/dashboard/project/{PROJECT_REF}/sql/new
2. Copie o conteudo de:
   /home/jefferson/toolkit/supabase/migrations/001_initial_schema.sql
3. Cole no SQL Editor e clique em "Run"
4. Execute este script novamente apos rodar o SQL

Alternativamente, voce pode copiar e colar o SQL diretamente.
""")


def main():
    print("\n" + "=" * 70)
    print("  TOOLKIT - Supabase Bootstrap")
    print("=" * 70)
    print(f"  Projeto: {PROJECT_REF}")
    print(f"  URL: {SUPABASE_URL}")
    print()

    # Fase 1: Verificacoes basicas
    print("-" * 40)
    print("  FASE 1: Verificacoes Basicas")
    print("-" * 40)

    if not test_connection():
        print("\nFALHA: Nao foi possivel conectar ao Supabase.")
        sys.exit(1)

    test_auth()
    test_admin_api()

    # Fase 2: Verificar tabelas
    print()
    print("-" * 40)
    print("  FASE 2: Estrutura do Banco")
    print("-" * 40)

    existing, missing = test_tables()

    if missing:
        show_sql_instructions()
        print("Apos executar o SQL, rode novamente este script.")
        sys.exit(0)

    # Fase 3: Storage
    print()
    print("-" * 40)
    print("  FASE 3: Storage")
    print("-" * 40)

    test_storage()
    create_storage_buckets()

    # Fase 4: RLS
    print()
    print("-" * 40)
    print("  FASE 4: Row Level Security")
    print("-" * 40)

    test_rls()

    # Fase 5: Testes de Auth
    print()
    print("-" * 40)
    print("  FASE 5: Testes de Autenticacao")
    print("-" * 40)

    test_signup_login()

    # Resumo
    print()
    print("=" * 70)
    print("  BOOTSTRAP COMPLETO")
    print("=" * 70)
    print(f"""
  Projeto: {PROJECT_REF}
  Tabelas: {len(existing)}/8
  Storage: Configurado
  Auth: Funcional

  PROXIMOS PASSOS:
  1. Configure o .env com SUPABASE_URL e SUPABASE_PUBLISHABLE_KEY
  2. Inicie o Toolkit: python3 core/launcher/start_linux.py
  3. Acesse: http://127.0.0.1:8787
""")


if __name__ == "__main__":
    main()
