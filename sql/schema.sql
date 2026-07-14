-- =========================================================
-- LIFE OS — Esquema de base de datos para Supabase (Postgres)
-- Ejecutar en: Supabase Dashboard > SQL Editor > New query
-- Es seguro volver a correrlo (usa IF NOT EXISTS donde aplica)
-- =========================================================

-- ---------- ACADÉMICO: DOCUMENTOS SUBIDOS ----------
create table if not exists documents (
    id uuid primary key default gen_random_uuid(),
    materia text not null,                 -- Cálculo | Álgebra Lineal | Programación 1
    tipo text not null,                    -- silabo | material_clase | quiz | grabacion | autonomo | otro
    subtipo text,                          -- teoria_cpp | practica_python | null
    nombre_archivo text not null,
    unidad text,                           -- Unidad 1, 2, 3, 4 (si aplica)
    contenido_extraido text,               -- texto extraído del PDF/imagen/txt
    analisis_ia jsonb,                     -- resultado estructurado del análisis con Grok
    estado text default 'pendiente',       -- pendiente | analizado | error
    creado_en timestamptz default now()
);

-- ---------- FLASHCARDS ----------
create table if not exists flashcards (
    id uuid primary key default gen_random_uuid(),
    materia text not null,
    tema text,
    tipo text default 'conceptual',        -- conceptual | comparativa | procedimiento | error | examen
    pregunta text not null,
    respuesta text not null,
    dificultad text default 'medio',       -- facil | medio | dificil
    origen_documento_id uuid references documents(id) on delete set null,
    veces_revisada int default 0,
    veces_correcta int default 0,
    proxima_revision date default current_date,  -- spaced repetition
    creado_en timestamptz default now()
);

-- ---------- BANCO DE ERRORES / ACTIVE RECALL LOG ----------
create table if not exists banco_errores (
    id uuid primary key default gen_random_uuid(),
    materia text not null,
    tema text,
    pregunta text not null,
    respuesta_correcta text not null,
    respuesta_usuario text,
    origen text,                            -- flashcard | quiz_simulado | autonomo
    resuelto boolean default false,
    creado_en timestamptz default now()
);

-- ---------- AUTÓNOMOS ----------
create table if not exists autonomos (
    id uuid primary key default gen_random_uuid(),
    materia text not null,
    nombre text not null,
    tema text,
    objetivo text,
    conceptos_necesarios text,
    explicacion_paso_a_paso text,
    error_frecuente text,
    ejercicio_similar text,
    nivel_dificultad int default 3,          -- 1 a 5
    estado text default 'pendiente',         -- pendiente | en_proceso | dominado
    documento_id uuid references documents(id) on delete set null,
    creado_en timestamptz default now()
);

-- ---------- PLANIFICADOR / TAREAS UNIVERSIDAD ----------
create table if not exists tareas (
    id uuid primary key default gen_random_uuid(),
    materia text,
    nombre text not null,
    fecha_entrega date,
    prioridad text default 'media',          -- alta | media | baja
    estado text default 'pendiente',         -- pendiente | en_proceso | finalizado
    creado_en timestamptz default now()
);

-- ---------- CALENDARIO ----------
create table if not exists eventos_calendario (
    id uuid primary key default gen_random_uuid(),
    titulo text not null,
    tipo text default 'evento',              -- examen | entrega | evento | habito
    fecha date not null,
    hora time,
    notas text,
    creado_en timestamptz default now()
);

-- ---------- SESIONES DE ESTUDIO / PROGRESO ----------
create table if not exists progreso_materia (
    id uuid primary key default gen_random_uuid(),
    materia text unique not null,
    porcentaje_completado int default 0,
    temas_dominados text[],
    temas_pendientes text[],
    actualizado_en timestamptz default now()
);

create table if not exists sesiones_estudio (
    id uuid primary key default gen_random_uuid(),
    materia text,
    tipo text,                               -- active_recall | flashcards | examen_simulado | autonomos
    duracion_minutos int,
    puntaje numeric,
    creado_en timestamptz default now()
);

-- ---------- HÁBITOS Y RUTINAS ----------
create table if not exists habitos (
    id uuid primary key default gen_random_uuid(),
    nombre text not null,
    categoria text,                          -- manana | noche | hair_care | skincare | personal_care
    activo boolean default true
);

create table if not exists habito_logs (
    id uuid primary key default gen_random_uuid(),
    habito_id uuid references habitos(id) on delete cascade,
    fecha date default current_date,
    completado boolean default false
);

-- ---------- RECORDATORIOS ----------
create table if not exists recordatorios (
    id uuid primary key default gen_random_uuid(),
    titulo text not null,
    fecha date,
    hora time,
    repeticion text default 'ninguna',       -- ninguna | diario | semanal | mensual
    activo boolean default true
);

-- ---------- SALUD: HIDRATACIÓN ----------
create table if not exists hidratacion_logs (
    id uuid primary key default gen_random_uuid(),
    fecha date default current_date,
    litros numeric default 0
);

-- ---------- SALUD: ALIMENTACIÓN ----------
create table if not exists comidas (
    id uuid primary key default gen_random_uuid(),
    fecha date default current_date,
    tipo text,                               -- desayuno | almuerzo | snack | cena
    descripcion text,
    hora time,
    evaluacion_ia text
);

-- ---------- GYM ----------
create table if not exists gym_sesiones (
    id uuid primary key default gen_random_uuid(),
    fecha date default current_date,
    tipo text,
    duracion_minutos int,
    ejercicios text,
    notas text
);

-- ---------- DIARIO / ESTADO EMOCIONAL ----------
create table if not exists diario (
    id uuid primary key default gen_random_uuid(),
    fecha date default current_date,
    contenido text,
    estado_animo text,                       -- bien | normal | cansada
    energia int,                             -- 1-10
    estres int,                              -- 1-10
    comentario text
);

-- ---------- FINANZAS ----------
create table if not exists finanzas (
    id uuid primary key default gen_random_uuid(),
    fecha date default current_date,
    tipo text,                               -- ingreso | gasto
    categoria text,
    monto numeric not null,
    descripcion text
);

-- ---------- METAS ----------
create table if not exists metas (
    id uuid primary key default gen_random_uuid(),
    titulo text not null,
    categoria text,                          -- anual | vision_board | libros | ielts | idiomas | tesis
    estado text default 'pendiente',
    fecha_objetivo date,
    notas text
);

-- ---------- POMODORO ----------
create table if not exists pomodoro_sesiones (
    id uuid primary key default gen_random_uuid(),
    fecha timestamptz default now(),
    duracion_minutos int,
    materia text
);

-- Índices útiles
create index if not exists idx_flashcards_materia on flashcards(materia);
create index if not exists idx_flashcards_revision on flashcards(proxima_revision);
create index if not exists idx_documents_materia on documents(materia);
create index if not exists idx_tareas_fecha on tareas(fecha_entrega);
