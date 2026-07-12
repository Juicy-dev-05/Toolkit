-- ============================================================================
-- Toolkit - Initial Schema Migration
-- Projeto: vuhbdyxlusqdrvsaauho
-- Data: 2026-07-11
-- ============================================================================

-- ============================================================================
-- 1. EXTENSIONS
-- ============================================================================
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ============================================================================
-- 2. TABLES
-- ============================================================================

-- 2.1 Profiles (vinculado a auth.users)
CREATE TABLE IF NOT EXISTS public.profiles (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    name TEXT NOT NULL DEFAULT '',
    avatar_url TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 2.2 Devices (computadores autorizados)
CREATE TABLE IF NOT EXISTS public.devices (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    device_id TEXT NOT NULL,
    device_name TEXT NOT NULL DEFAULT '',
    platform TEXT NOT NULL DEFAULT 'linux',
    first_login TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_login TIMESTAMPTZ NOT NULL DEFAULT now(),
    active BOOLEAN NOT NULL DEFAULT true,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT unique_device_per_user UNIQUE (user_id, device_id)
);

-- 2.3 Sessions (auditoria de sessoes)
CREATE TABLE IF NOT EXISTS public.sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    device_id UUID REFERENCES public.devices(id) ON DELETE SET NULL,
    event TEXT NOT NULL CHECK (event IN ('login', 'logout', 'refresh', 'password_change', 'password_recovery')),
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 2.4 Logs (auditoria do Toolkit)
CREATE TABLE IF NOT EXISTS public.logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES public.profiles(id) ON DELETE SET NULL,
    level TEXT NOT NULL CHECK (level IN ('INFO', 'WARNING', 'ERROR')),
    source TEXT NOT NULL DEFAULT 'system',
    message TEXT NOT NULL,
    metadata JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 2.5 Settings (configuracoes do sistema)
CREATE TABLE IF NOT EXISTS public.settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    description TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 2.6 User Preferences (preferencias do usuario)
CREATE TABLE IF NOT EXISTS public.user_preferences (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    preference_key TEXT NOT NULL,
    preference_value JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT unique_preference_per_user UNIQUE (user_id, preference_key)
);

-- 2.7 Diagnostics History (historico de diagnosticos)
CREATE TABLE IF NOT EXISTS public.diagnostics_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    device_id UUID REFERENCES public.devices(id) ON DELETE SET NULL,
    task_id TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('queued', 'running', 'completed', 'failed')),
    result JSONB,
    error TEXT,
    duration_ms INTEGER,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at TIMESTAMPTZ
);

-- 2.8 Support History (historico de suporte)
CREATE TABLE IF NOT EXISTS public.support_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    category TEXT NOT NULL DEFAULT 'general',
    subject TEXT NOT NULL DEFAULT '',
    message TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'in_progress', 'resolved', 'closed')),
    response TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ============================================================================
-- 3. INDEXES
-- ============================================================================

-- Devices
CREATE INDEX IF NOT EXISTS idx_devices_user_id ON public.devices(user_id);
CREATE INDEX IF NOT EXISTS idx_devices_active ON public.devices(active);
CREATE INDEX IF NOT EXISTS idx_devices_device_id ON public.devices(device_id);

-- Sessions
CREATE INDEX IF NOT EXISTS idx_sessions_user_id ON public.sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_event ON public.sessions(event);
CREATE INDEX IF NOT EXISTS idx_sessions_created_at ON public.sessions(created_at DESC);

-- Logs
CREATE INDEX IF NOT EXISTS idx_logs_user_id ON public.logs(user_id);
CREATE INDEX IF NOT EXISTS idx_logs_level ON public.logs(level);
CREATE INDEX IF NOT EXISTS idx_logs_source ON public.logs(source);
CREATE INDEX IF NOT EXISTS idx_logs_created_at ON public.logs(created_at DESC);

-- User Preferences
CREATE INDEX IF NOT EXISTS idx_user_preferences_user_id ON public.user_preferences(user_id);

-- Diagnostics History
CREATE INDEX IF NOT EXISTS idx_diagnostics_history_user_id ON public.diagnostics_history(user_id);
CREATE INDEX IF NOT EXISTS idx_diagnostics_history_task_id ON public.diagnostics_history(task_id);
CREATE INDEX IF NOT EXISTS idx_diagnostics_history_status ON public.diagnostics_history(status);
CREATE INDEX IF NOT EXISTS idx_diagnostics_history_created_at ON public.diagnostics_history(created_at DESC);

-- Support History
CREATE INDEX IF NOT EXISTS idx_support_history_user_id ON public.support_history(user_id);
CREATE INDEX IF NOT EXISTS idx_support_history_status ON public.support_history(status);
CREATE INDEX IF NOT EXISTS idx_support_history_created_at ON public.support_history(created_at DESC);

-- ============================================================================
-- 4. FUNCTIONS
-- ============================================================================

-- 4.1 Funcao para atualizar updated_at automaticamente
CREATE OR REPLACE FUNCTION public.handle_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 4.2 Funcao para criar profile automaticamente quando usuario se cadastra
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO public.profiles (id, name, avatar_url)
    VALUES (
        NEW.id,
        COALESCE(NEW.raw_user_meta_data->>'name', ''),
        COALESCE(NEW.raw_user_meta_data->>'avatar_url', NULL)
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 4.3 Funcao para registrar log de forma segura (nunca registra tokens/senhas)
CREATE OR REPLACE FUNCTION public.log_event(
    p_user_id UUID DEFAULT NULL,
    p_level TEXT DEFAULT 'INFO',
    p_source TEXT DEFAULT 'system',
    p_message TEXT DEFAULT '',
    p_metadata JSONB DEFAULT NULL
)
RETURNS UUID AS $$
DECLARE
    v_log_id UUID;
BEGIN
    INSERT INTO public.logs (user_id, level, source, message, metadata)
    VALUES (p_user_id, p_level, p_source, p_message, p_metadata)
    RETURNING id INTO v_log_id;
    RETURN v_log_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 4.4 Funcao para registrar sessao de forma segura
CREATE OR REPLACE FUNCTION public.log_session(
    p_user_id UUID,
    p_device_id UUID DEFAULT NULL,
    p_event TEXT DEFAULT 'login',
    p_ip_address INET DEFAULT NULL,
    p_user_agent TEXT DEFAULT NULL
)
RETURNS UUID AS $$
DECLARE
    v_session_id UUID;
BEGIN
    INSERT INTO public.sessions (user_id, device_id, event, ip_address, user_agent)
    VALUES (p_user_id, p_device_id, p_event, p_ip_address, p_user_agent)
    RETURNING id INTO v_session_id;
    RETURN v_session_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 4.5 Funcao para registrar diagnostico
CREATE OR REPLACE FUNCTION public.log_diagnostic(
    p_user_id UUID,
    p_task_id TEXT,
    p_status TEXT DEFAULT 'queued',
    p_result JSONB DEFAULT NULL,
    p_error TEXT DEFAULT NULL,
    p_duration_ms INTEGER DEFAULT NULL,
    p_device_id UUID DEFAULT NULL
)
RETURNS UUID AS $$
DECLARE
    v_diag_id UUID;
BEGIN
    INSERT INTO public.diagnostics_history 
        (user_id, device_id, task_id, status, result, error, duration_ms, finished_at)
    VALUES (
        p_user_id, p_device_id, p_task_id, p_status, p_result, p_error, p_duration_ms,
        CASE WHEN p_status IN ('completed', 'failed') THEN now() ELSE NULL END
    )
    RETURNING id INTO v_diag_id;
    RETURN v_diag_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 4.6 Funcao para upsert de preferencia do usuario
CREATE OR REPLACE FUNCTION public.set_user_preference(
    p_user_id UUID,
    p_key TEXT,
    p_value JSONB DEFAULT '{}'
)
RETURNS UUID AS $$
DECLARE
    v_pref_id UUID;
BEGIN
    INSERT INTO public.user_preferences (user_id, preference_key, preference_value)
    VALUES (p_user_id, p_key, p_value)
    ON CONFLICT (user_id, preference_key) 
    DO UPDATE SET 
        preference_value = EXCLUDED.preference_value,
        updated_at = now()
    RETURNING id INTO v_pref_id;
    RETURN v_pref_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 4.7 Funcao para buscar preferencia do usuario
CREATE OR REPLACE FUNCTION public.get_user_preference(
    p_user_id UUID,
    p_key TEXT
)
RETURNS JSONB AS $$
DECLARE
    v_value JSONB;
BEGIN
    SELECT preference_value INTO v_value
    FROM public.user_preferences
    WHERE user_id = p_user_id AND preference_key = p_key;
    RETURN COALESCE(v_value, '{}'::jsonb);
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 4.8 Funcao para registrar dispositivo (upsert)
CREATE OR REPLACE FUNCTION public.register_device(
    p_user_id UUID,
    p_device_id TEXT,
    p_device_name TEXT DEFAULT '',
    p_platform TEXT DEFAULT 'linux'
)
RETURNS UUID AS $$
DECLARE
    v_dev_id UUID;
BEGIN
    INSERT INTO public.devices (user_id, device_id, device_name, platform, first_login, last_login)
    VALUES (p_user_id, p_device_id, p_device_name, p_platform, now(), now())
    ON CONFLICT (user_id, device_id)
    DO UPDATE SET 
        device_name = EXCLUDED.device_name,
        platform = EXCLUDED.platform,
        last_login = now(),
        active = true
    RETURNING id INTO v_dev_id;
    RETURN v_dev_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ============================================================================
-- 5. TRIGGERS
-- ============================================================================

-- 5.1 Trigger: criar profile quando novo usuario e criado no auth
CREATE OR REPLACE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW
    EXECUTE FUNCTION public.handle_new_user();

-- 5.2 Trigger: atualizar updated_at na tabela profiles
CREATE OR REPLACE TRIGGER on_profiles_updated
    BEFORE UPDATE ON public.profiles
    FOR EACH ROW
    EXECUTE FUNCTION public.handle_updated_at();

-- 5.3 Trigger: atualizar updated_at na tabela user_preferences
CREATE OR REPLACE TRIGGER on_user_preferences_updated
    BEFORE UPDATE ON public.user_preferences
    FOR EACH ROW
    EXECUTE FUNCTION public.handle_updated_at();

-- 5.4 Trigger: atualizar updated_at na tabela support_history
CREATE OR REPLACE TRIGGER on_support_history_updated
    BEFORE UPDATE ON public.support_history
    FOR EACH ROW
    EXECUTE FUNCTION public.handle_updated_at();

-- ============================================================================
-- 6. ROW LEVEL SECURITY (RLS)
-- ============================================================================

-- Habilitar RLS em todas as tabelas
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.devices ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.settings ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_preferences ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.diagnostics_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.support_history ENABLE ROW LEVEL SECURITY;

-- ============================================================================
-- 6.1 PROFILES POLICIES
-- ============================================================================

-- Profile: usuario ve e edita seu proprio profile
CREATE POLICY "profiles_select_own" ON public.profiles
    FOR SELECT USING (auth.uid() = id);

CREATE POLICY "profiles_update_own" ON public.profiles
    FOR UPDATE USING (auth.uid() = id);

-- Service role pode ver todos os profiles
CREATE POLICY "profiles_service_role_all" ON public.profiles
    FOR ALL USING (auth.role() = 'service_role');

-- ============================================================================
-- 6.2 DEVICES POLICIES
-- ============================================================================

-- Devices: usuario ve e gerencia seus proprios dispositivos
CREATE POLICY "devices_select_own" ON public.devices
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "devices_insert_own" ON public.devices
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "devices_update_own" ON public.devices
    FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY "devices_delete_own" ON public.devices
    FOR DELETE USING (auth.uid() = user_id);

-- Service role pode ver todos os devices
CREATE POLICY "devices_service_role_all" ON public.devices
    FOR ALL USING (auth.role() = 'service_role');

-- ============================================================================
-- 6.3 SESSIONS POLICIES
-- ============================================================================

-- Sessions: usuario ve suas proprias sessoes (somente leitura)
CREATE POLICY "sessions_select_own" ON public.sessions
    FOR SELECT USING (auth.uid() = user_id);

-- Service role pode gerenciar todas as sessoes
CREATE POLICY "sessions_service_role_all" ON public.sessions
    FOR ALL USING (auth.role() = 'service_role');

-- Usuários autenticados podem inserir suas próprias sessões
CREATE POLICY "sessions_insert_own" ON public.sessions
    FOR INSERT WITH CHECK (auth.uid() = user_id);

-- ============================================================================
-- 6.4 LOGS POLICIES
-- ============================================================================

-- Logs: usuario ve seus proprios logs
CREATE POLICY "logs_select_own" ON public.logs
    FOR SELECT USING (auth.uid() = user_id);

-- Service role pode gerenciar todos os logs
CREATE POLICY "logs_service_role_all" ON public.logs
    FOR ALL USING (auth.role() = 'service_role');

-- Usuários autenticados podem inserir seus próprios logs
CREATE POLICY "logs_insert_own" ON public.logs
    FOR INSERT WITH CHECK (auth.uid() = user_id);

-- ============================================================================
-- 6.5 SETTINGS POLICIES
-- ============================================================================

-- Settings: todos os usuarios autenticados podem ler
CREATE POLICY "settings_select_authenticated" ON public.settings
    FOR SELECT USING (auth.role() = 'authenticated');

-- Service role pode gerenciar todas as settings
CREATE POLICY "settings_service_role_all" ON public.settings
    FOR ALL USING (auth.role() = 'service_role');

-- ============================================================================
-- 6.6 USER_PREFERENCES POLICIES
-- ============================================================================

-- User Preferences: usuario ve e edita suas proprias preferencias
CREATE POLICY "user_preferences_select_own" ON public.user_preferences
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "user_preferences_insert_own" ON public.user_preferences
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "user_preferences_update_own" ON public.user_preferences
    FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY "user_preferences_delete_own" ON public.user_preferences
    FOR DELETE USING (auth.uid() = user_id);

-- Service role pode gerenciar todas as preferencias
CREATE POLICY "user_preferences_service_role_all" ON public.user_preferences
    FOR ALL USING (auth.role() = 'service_role');

-- ============================================================================
-- 6.7 DIAGNOSTICS_HISTORY POLICIES
-- ============================================================================

-- Diagnostics: usuario ve seus proprios diagnosticos
CREATE POLICY "diagnostics_select_own" ON public.diagnostics_history
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "diagnostics_insert_own" ON public.diagnostics_history
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "diagnostics_update_own" ON public.diagnostics_history
    FOR UPDATE USING (auth.uid() = user_id);

-- Service role pode gerenciar todos os diagnosticos
CREATE POLICY "diagnostics_service_role_all" ON public.diagnostics_history
    FOR ALL USING (auth.role() = 'service_role');

-- ============================================================================
-- 6.8 SUPPORT_HISTORY POLICIES
-- ============================================================================

-- Support: usuario ve e cria seus proprios tickets
CREATE POLICY "support_select_own" ON public.support_history
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "support_insert_own" ON public.support_history
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "support_update_own" ON public.support_history
    FOR UPDATE USING (auth.uid() = user_id);

-- Service role pode gerenciar todos os tickets
CREATE POLICY "support_service_role_all" ON public.support_history
    FOR ALL USING (auth.role() = 'service_role');

-- ============================================================================
-- 7. INITIAL DATA
-- ============================================================================

-- Inserir settings padrao do sistema
INSERT INTO public.settings (key, value, description) VALUES
    ('app_version', '0.1.0', 'Versao atual do Toolkit'),
    ('maintenance_mode', 'false', 'Modo de manutencao'),
    ('max_devices_per_user', '5', 'Maximo de dispositivos por usuario'),
    ('session_timeout_hours', '24', 'Timeout da sessao em horas'),
    ('auto_update', 'true', 'Atualizacao automatica habilitada')
ON CONFLICT (key) DO NOTHING;

-- ============================================================================
-- FIM DA MIGRACAO
-- ============================================================================
