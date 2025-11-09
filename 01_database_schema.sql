-- ============================================================================
-- RFP Assistant - Database Schema (Phase 0)
-- ============================================================================
-- PostgreSQL 15+
-- Date: November 9, 2025
-- 
-- This schema supports the core Phase 0 functionality:
-- - RFP document management with Questions JSON (JSONB)
-- - Q&A library for approved answers
-- - Stakeholder directory for recommendations
-- ============================================================================

-- Drop existing tables if they exist (for development/testing)
DROP TABLE IF EXISTS rfp_documents CASCADE;
DROP TABLE IF EXISTS qa_library CASCADE;
DROP TABLE IF EXISTS stakeholders CASCADE;

-- ============================================================================
-- TABLE: rfp_documents
-- ============================================================================
-- Stores uploaded RFP documents and their processing state
-- The questions_json field is the single source of truth for all questions,
-- answers, confidence scores, and review status
-- ============================================================================

CREATE TABLE rfp_documents (
    -- Primary key
    id SERIAL PRIMARY KEY,
    
    -- File metadata
    filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_type VARCHAR(10) NOT NULL,  -- docx, pdf, xlsx, txt
    file_size INTEGER,  -- in bytes
    
    -- Processing metadata
    status VARCHAR(50) NOT NULL DEFAULT 'uploaded',
    -- Status values: 'uploaded', 'processing', 'review', 'completed', 'error'
    
    llm_provider VARCHAR(50),  -- openai, anthropic
    llm_model VARCHAR(100),  -- gpt-3.5-turbo, claude-haiku-3-5-20241022, etc.
    
    -- Questions and answers (SINGLE SOURCE OF TRUTH)
    -- This JSONB field stores all questions extracted from the RFP,
    -- their matched answers, confidence scores, and review status
    -- Structure defined in RFP_Quick_Reference.md
    questions_json JSONB,
    
    -- Summary statistics (denormalized for quick access)
    total_questions INTEGER DEFAULT 0,
    answered_questions INTEGER DEFAULT 0,
    high_confidence_count INTEGER DEFAULT 0,
    mid_confidence_count INTEGER DEFAULT 0,
    low_confidence_count INTEGER DEFAULT 0,
    
    -- Processing metadata
    processing_started_at TIMESTAMP,
    processing_completed_at TIMESTAMP,
    processing_duration_seconds INTEGER,
    error_message TEXT,
    
    -- Timestamps
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for rfp_documents
CREATE INDEX idx_rfp_status ON rfp_documents(status);
CREATE INDEX idx_rfp_created_at ON rfp_documents(created_at DESC);
CREATE INDEX idx_rfp_filename ON rfp_documents(filename);

-- GIN index for JSONB queries (enables efficient JSON querying)
CREATE INDEX idx_rfp_questions_json ON rfp_documents USING GIN (questions_json);

-- Trigger to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_rfp_documents_updated_at
    BEFORE UPDATE ON rfp_documents
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- TABLE: qa_library
-- ============================================================================
-- Stores the official Q&A library with approved verbatim answers
-- These answers must NEVER be modified by the AI - always returned exactly as-is
-- Managed via CSV upload (full replacement, not incremental edits)
-- ============================================================================

CREATE TABLE qa_library (
    -- Primary key
    id SERIAL PRIMARY KEY,
    
    -- Q&A content
    question VARCHAR(1000) NOT NULL,
    answer TEXT NOT NULL,
    
    -- Optional categorization
    category VARCHAR(100),
    
    -- Optional metadata (for future enhancements)
    tags TEXT[],  -- Array of tags for better matching
    keywords TEXT[],  -- Array of keywords for search
    
    -- Audit fields
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for qa_library
CREATE INDEX idx_qa_category ON qa_library(category);
CREATE INDEX idx_qa_question ON qa_library USING GIN (to_tsvector('english', question));
CREATE INDEX idx_qa_answer ON qa_library USING GIN (to_tsvector('english', answer));

-- Trigger for updated_at
CREATE TRIGGER update_qa_library_updated_at
    BEFORE UPDATE ON qa_library
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- TABLE: stakeholders
-- ============================================================================
-- Stores contact information for subject matter experts
-- Used to recommend who to contact for questions that need research
-- Phase 0: CSV import only (no in-app CRUD)
-- Future phases: Full CRUD interface
-- ============================================================================

CREATE TABLE stakeholders (
    -- Primary key
    id SERIAL PRIMARY KEY,
    
    -- Contact information
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255),
    phone VARCHAR(50),
    
    -- Expertise and role
    title VARCHAR(255),
    department VARCHAR(255),
    expertise TEXT,  -- Free-text description of expertise areas
    
    -- Contact metadata
    contact_info TEXT,  -- Additional contact details (office, extension, etc.)
    notes TEXT,  -- Optional notes about when to contact this person
    
    -- Status
    active BOOLEAN DEFAULT true,
    
    -- Timestamps
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for stakeholders
CREATE INDEX idx_stakeholders_name ON stakeholders(name);
CREATE INDEX idx_stakeholders_active ON stakeholders(active);
CREATE INDEX idx_stakeholders_expertise ON stakeholders USING GIN (to_tsvector('english', expertise));

-- Trigger for updated_at
CREATE TRIGGER update_stakeholders_updated_at
    BEFORE UPDATE ON stakeholders
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- COMMENTS
-- ============================================================================

COMMENT ON TABLE rfp_documents IS 'Stores RFP documents and their processing state. The questions_json field is the single source of truth for all questions and answers.';
COMMENT ON COLUMN rfp_documents.questions_json IS 'JSONB field containing all questions, answers, confidence scores, and review status. See RFP_Quick_Reference.md for structure.';
COMMENT ON COLUMN rfp_documents.status IS 'Processing status: uploaded, processing, review, completed, error';

COMMENT ON TABLE qa_library IS 'Official Q&A library with approved verbatim answers. Managed via CSV upload. Answers must NEVER be modified by AI.';
COMMENT ON COLUMN qa_library.question IS 'The question text from the approved Q&A library';
COMMENT ON COLUMN qa_library.answer IS 'The approved verbatim answer. MUST be returned exactly as-is, never modified.';

COMMENT ON TABLE stakeholders IS 'Contact information for subject matter experts who can provide answers for questions needing research.';
COMMENT ON COLUMN stakeholders.expertise IS 'Free-text description of areas of expertise, used to recommend stakeholders for specific question types.';

-- ============================================================================
-- VERIFICATION QUERIES
-- ============================================================================
-- Run these queries to verify the schema was created successfully
-- ============================================================================

-- List all tables
SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename;

-- Verify rfp_documents structure
SELECT column_name, data_type, character_maximum_length, is_nullable
FROM information_schema.columns
WHERE table_name = 'rfp_documents'
ORDER BY ordinal_position;

-- Verify qa_library structure
SELECT column_name, data_type, character_maximum_length, is_nullable
FROM information_schema.columns
WHERE table_name = 'qa_library'
ORDER BY ordinal_position;

-- Verify stakeholders structure
SELECT column_name, data_type, character_maximum_length, is_nullable
FROM information_schema.columns
WHERE table_name = 'stakeholders'
ORDER BY ordinal_position;

-- List all indexes
SELECT indexname, tablename FROM pg_indexes WHERE schemaname = 'public' ORDER BY tablename, indexname;

-- ============================================================================
-- END OF SCHEMA
-- ============================================================================
