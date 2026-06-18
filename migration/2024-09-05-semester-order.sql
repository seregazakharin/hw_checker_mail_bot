ALTER TABLE semester ADD COLUMN "order" INTEGER;

CREATE UNIQUE INDEX IF NOT EXISTS semester_order_unique
ON semester (
  "order"
);
