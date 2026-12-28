-- Esquema para MySQL 8.0.16 ou superior.
-- A criação do banco exige as permissões correspondentes no servidor.
CREATE DATABASE IF NOT EXISTS minha_bateria_social
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;

USE minha_bateria_social;

-- A senha deve ser armazenada como hash gerado pelo backend, nunca em texto puro.
CREATE TABLE IF NOT EXISTS usuarios (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    email VARCHAR(254) NOT NULL,
    senha_hash VARCHAR(255) NOT NULL,
    tema ENUM('claro', 'escuro') NOT NULL DEFAULT 'escuro',
    criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uk_usuarios_email (email)
) ENGINE = InnoDB DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

-- Apenas estados personalizados precisam ser salvos aqui. Para posições sem
-- personalização, o backend deve usar os valores padrão da aplicação.
CREATE TABLE IF NOT EXISTS estados_personalizados (
    usuario_id BIGINT UNSIGNED NOT NULL,
    posicao TINYINT UNSIGNED NOT NULL,
    nome VARCHAR(255) NOT NULL,
    emoji VARCHAR(32) NOT NULL,
    mensagem TEXT NOT NULL,
    PRIMARY KEY (usuario_id, posicao),
    CONSTRAINT chk_estados_posicao CHECK (posicao BETWEEN 0 AND 6),
    CONSTRAINT fk_estados_usuario FOREIGN KEY (usuario_id)
        REFERENCES usuarios (id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

-- O texto preserva o estado exibido no momento do registro, mesmo que a
-- personalização mude depois. A posição permite calcular a média do gráfico.
-- data_hora_local é a data e hora locais exibidas ao usuário, sem fuso horário.
CREATE TABLE IF NOT EXISTS registros (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    usuario_id BIGINT UNSIGNED NOT NULL,
    posicao_estado TINYINT UNSIGNED NOT NULL,
    estado VARCHAR(255) NOT NULL,
    data_hora_local DATETIME NOT NULL,
    PRIMARY KEY (id),
    KEY idx_registros_usuario_data (usuario_id, data_hora_local),
    CONSTRAINT chk_registros_posicao CHECK (posicao_estado BETWEEN 0 AND 6),
    CONSTRAINT fk_registros_usuario FOREIGN KEY (usuario_id)
        REFERENCES usuarios (id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

create table if not exists configuracoes (
    usuario_id BIGINT UNSIGNED NOT NULL,
    chave VARCHAR(255) NOT NULL,
    valor TEXT NOT NULL,
    PRIMARY KEY (usuario_id, chave),
    CONSTRAINT fk_configuracoes_usuario FOREIGN KEY (usuario_id)
        REFERENCES usuarios (id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

