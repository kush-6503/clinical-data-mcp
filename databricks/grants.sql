-- Replace demo_catalog and demo_reader with your actual sandbox names.
-- Run as an authorized owner/admin, not as the MCP service identity.
GRANT USE CATALOG ON CATALOG demo_catalog TO `demo_reader`;
GRANT USE SCHEMA ON SCHEMA demo_catalog.clinical_demo TO `demo_reader`;
GRANT SELECT ON TABLE demo_catalog.clinical_demo.gold TO `demo_reader`;
GRANT SELECT ON TABLE demo_catalog.clinical_demo.quality TO `demo_reader`;
-- Do not grant bronze/silver/quarantine access or write privileges.
