-- Sự kiện gửi cho app dịch vụ (webhook) + hàng đợi gửi lại + bia mộ cho người dùng đã xoá vĩnh viễn.
ALTER TABLE apps ADD COLUMN webhook_url text;
ALTER TABLE apps ADD COLUMN webhook_secret text;           -- khoá ký HMAC; cần bản rõ nên không băm
ALTER TABLE apps ADD COLUMN webhook_events text[];         -- NULL = nhận mọi loại

CREATE TABLE app_events (
    seq         bigserial PRIMARY KEY,                     -- id công khai: evt_ + seq 12 chữ số (tăng dần, dùng làm con trỏ)
    app_id      uuid NOT NULL REFERENCES apps(id) ON DELETE CASCADE,
    type        text NOT NULL,
    object_id   uuid,                                      -- đối tượng của sự kiện; giữ thứ tự gửi theo từng đối tượng
    actor       jsonb NOT NULL,
    data        jsonb NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX app_events_app_idx ON app_events (app_id, seq);

CREATE TABLE webhook_deliveries (
    event_seq        bigint PRIMARY KEY REFERENCES app_events(seq) ON DELETE CASCADE,
    app_id           uuid NOT NULL REFERENCES apps(id) ON DELETE CASCADE,
    status           text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'done', 'failed')),
    attempts         integer NOT NULL DEFAULT 0,
    next_attempt_at  timestamptz NOT NULL DEFAULT now(),
    last_status      integer,
    last_error       text,
    delivered_at     timestamptz
);
CREATE INDEX webhook_deliveries_due_idx ON webhook_deliveries (next_attempt_at) WHERE status = 'pending';

CREATE TABLE user_tombstones (
    user_id    uuid PRIMARY KEY,
    app_id     uuid NOT NULL REFERENCES apps(id) ON DELETE CASCADE,
    purged_at  timestamptz NOT NULL DEFAULT now()
);
