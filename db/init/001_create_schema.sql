USE skincare_tracker;

CREATE TABLE IF NOT EXISTS skincare_entries (
    id CHAR(36) PRIMARY KEY,

    image_date DATE NOT NULL,

    image_bucket VARCHAR(255) NOT NULL,
    image_object_key VARCHAR(1024) NOT NULL,

    original_filename VARCHAR(255),
    content_type VARCHAR(100),
    size_bytes BIGINT UNSIGNED,

    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_image_date (image_date)
);
