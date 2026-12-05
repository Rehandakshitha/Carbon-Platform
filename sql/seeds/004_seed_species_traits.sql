-- Carbon Platform | Day 6 | Seed 004: provisional species trait candidates
-- Required CSV: /tmp/day6_species_traits_seed_v0.csv
-- Execute ONLY against carbon_platform_dev using:
--   psql -X -v ON_ERROR_STOP=1 -1 -f /tmp/004_seed_species_traits.sql
-- psql -1 provides one transaction. DO NOT add BEGIN or COMMIT to this file.
--
-- IMPORTANT: CSV values confidence='unassessed' and
-- review_status='pending_mentor_approval' do not meet the table's CHECK
-- constraints. They are mapped on insert to 'unreviewed' and 'candidate'.
-- Original values are retained in evidence_context.database_import.
-- Evidence is NOT approved for carbon-model calculations.

-- 1. Preconditions: correct database, 10 reference species, empty destination.
DO $$
BEGIN
  IF current_database() <> 'carbon_platform_dev' THEN
    RAISE EXCEPTION 'Wrong database: %, expected carbon_platform_dev', current_database();
  END IF;
  IF (SELECT COUNT(*) FROM carbon.species) <> 10 THEN
    RAISE EXCEPTION 'Expected 10 reference species/categories before trait import.';
  END IF;
  IF EXISTS (SELECT 1 FROM carbon.species_traits) THEN
    RAISE EXCEPTION 'Species traits already contain records. Initial import cancelled.';
  END IF;
END
$$;

-- 2. Keep exact column order from python/prepare_species_traits_seed.py.
CREATE TEMP TABLE _species_traits_stage (
  common_name TEXT,
  trait_name TEXT,
  numeric_value TEXT,
  text_value TEXT,
  unit TEXT,
  evidence_context TEXT,
  confidence TEXT,
  review_status TEXT,
  notes TEXT
) ON COMMIT DROP;

\copy _species_traits_stage (common_name, trait_name, numeric_value, text_value, unit, evidence_context, confidence, review_status, notes) FROM '/tmp/day6_species_traits_seed_v0.csv' WITH (FORMAT csv, HEADER true, NULL '')

-- 3. Strict checks before changing permanent tables.
DO $$
BEGIN
  IF (SELECT COUNT(*) FROM _species_traits_stage) <> 18 THEN
    RAISE EXCEPTION 'Expected 18 trait candidates in the CSV.';
  END IF;
  IF EXISTS (
    SELECT 1 FROM _species_traits_stage
    WHERE common_name IS NULL OR btrim(common_name) = ''
       OR trait_name IS NULL OR btrim(trait_name) = ''
  ) THEN
    RAISE EXCEPTION 'Found a blank species or trait name.';
  END IF;
  IF EXISTS (
    SELECT 1 FROM _species_traits_stage
    GROUP BY common_name, trait_name HAVING COUNT(*) > 1
  ) THEN
    RAISE EXCEPTION 'Duplicate (common_name, trait_name) in trait CSV.';
  END IF;
  IF EXISTS (
    SELECT 1 FROM _species_traits_stage t
    LEFT JOIN carbon.species s ON s.common_name = t.common_name
    WHERE s.species_id IS NULL
  ) THEN
    RAISE EXCEPTION 'Trait CSV refers to an unregistered species/category.';
  END IF;
  IF EXISTS (
    SELECT 1 FROM _species_traits_stage
    WHERE COALESCE(confidence,'') <> 'unassessed'
       OR COALESCE(review_status,'') <> 'pending_mentor_approval'
       OR COALESCE(notes,'') = ''
  ) THEN
    RAISE EXCEPTION 'Unexpected source confidence/review status or missing notes.';
  END IF;
  IF EXISTS (
    SELECT 1 FROM _species_traits_stage
    WHERE (numeric_value IS NULL) = (text_value IS NULL)
       OR trait_name NOT IN (
          'wood_density_g_cm3',
          'palm_stem_density_candidate_g_cm3',
          'ipcc_carbon_fraction_candidate',
          'growth_model_candidate_equation'
       )
       OR (trait_name = 'growth_model_candidate_equation' AND (numeric_value IS NOT NULL OR unit IS NOT NULL))
       OR (trait_name <> 'growth_model_candidate_equation' AND (text_value IS NOT NULL OR unit IS NULL))
       OR (trait_name IN ('wood_density_g_cm3','palm_stem_density_candidate_g_cm3') AND unit <> 'g/cm3')
       OR (trait_name = 'ipcc_carbon_fraction_candidate' AND unit <> 'fraction')
  ) THEN
    RAISE EXCEPTION 'Unexpected trait type, unit, or missing candidate value.';
  END IF;
  IF (SELECT COUNT(*) FROM _species_traits_stage WHERE trait_name = 'wood_density_g_cm3') <> 6
    OR (SELECT COUNT(*) FROM _species_traits_stage WHERE trait_name = 'palm_stem_density_candidate_g_cm3') <> 2
    OR (SELECT COUNT(*) FROM _species_traits_stage WHERE trait_name = 'ipcc_carbon_fraction_candidate') <> 6
    OR (SELECT COUNT(*) FROM _species_traits_stage WHERE trait_name = 'growth_model_candidate_equation') <> 4
  THEN
    RAISE EXCEPTION 'Unexpected number of candidates for one or more traits.';
  END IF;
  IF EXISTS (
    SELECT 1 FROM _species_traits_stage
    WHERE (trait_name = 'ipcc_carbon_fraction_candidate' AND NOT (numeric_value::numeric > 0 AND numeric_value::numeric < 1))
       OR (trait_name IN ('wood_density_g_cm3', 'palm_stem_density_candidate_g_cm3')
           AND NOT (numeric_value::numeric > 0 AND numeric_value::numeric <= 2))
  ) THEN
    RAISE EXCEPTION 'Invalid numeric candidate outside the pre-validated scientific bounds.';
  END IF;
  IF EXISTS (
    SELECT 1 FROM _species_traits_stage t
    WHERE jsonb_typeof(t.evidence_context::jsonb) IS DISTINCT FROM 'object'
       OR t.evidence_context::jsonb ->> 'evidence_status' IS DISTINCT FROM 'research_candidate_not_approved'
       OR jsonb_typeof(t.evidence_context::jsonb -> 'original_day5_row') IS DISTINCT FROM 'object'
  ) THEN
    RAISE EXCEPTION 'Evidence JSON is missing source context or candidate status.';
  END IF;
END
$$;

-- 4. Store a provenance pointer to the Day 5 library source and all 18 candidates.
--    Detailed scientific source URLs remain in each row's evidence_context.
WITH imported_source AS (
  INSERT INTO carbon.provenance (
    source_name, source_version, confidence, notes
  ) VALUES (
    'Day 5 species trait library (research candidates)',
    'v8_evidence_review',
    'unreviewed',
    'Imported from species_trait_library_v8_evidence_review.csv; original scientific source fields are preserved in evidence_context. Pending mentor review.'
  )
  RETURNING provenance_id
)
INSERT INTO carbon.species_traits (
  species_id, trait_name, numeric_value, text_value, unit,
  provenance_id, evidence_context, confidence, review_status, notes
)
SELECT
  sp.species_id,
  t.trait_name,
  t.numeric_value::numeric,
  t.text_value,
  t.unit,
  src.provenance_id,
  t.evidence_context::jsonb || jsonb_build_object(
    'database_import', jsonb_build_object(
      'original_confidence', t.confidence,
      'original_review_status', t.review_status,
      'mapped_confidence', 'unreviewed',
      'mapped_review_status', 'candidate',
      'import_batch', 'day6_seed_004'
    )
  ),
  'unreviewed',
  'candidate',
  t.notes
FROM _species_traits_stage t
JOIN carbon.species sp ON sp.common_name = t.common_name
CROSS JOIN imported_source src;

-- 5. Verify all candidates and links, otherwise the entire transaction rolls back.
DO $$
BEGIN
  IF (SELECT COUNT(*) FROM carbon.species_traits) <> 18 THEN
    RAISE EXCEPTION 'Expected 18 imported species trait records.';
  END IF;
  IF (SELECT COUNT(DISTINCT species_trait_id) FROM carbon.species_traits) <> 18 THEN
    RAISE EXCEPTION 'Missing unique species trait IDs.';
  END IF;
  IF EXISTS (
    SELECT 1 FROM carbon.species_traits
    WHERE review_status <> 'candidate'
       OR confidence <> 'unreviewed'
       OR provenance_id IS NULL
       OR evidence_context ->> 'evidence_status' IS DISTINCT FROM 'research_candidate_not_approved'
       OR evidence_context -> 'database_import' ->> 'original_review_status' IS DISTINCT FROM 'pending_mentor_approval'
  ) THEN
    RAISE EXCEPTION 'An imported trait lost source traceability or provisional status.';
  END IF;
END
$$;

SELECT COUNT(*) AS imported_traits,
       COUNT(*) FILTER (WHERE review_status = 'candidate') AS candidate_traits,
       COUNT(*) FILTER (WHERE confidence = 'unreviewed') AS unreviewed_traits,
       COUNT(DISTINCT species_id) AS species_with_traits
FROM carbon.species_traits;

SELECT trait_name, COUNT(*) AS records
FROM carbon.species_traits
GROUP BY trait_name
ORDER BY trait_name;

SELECT sp.common_name, t.trait_name, t.numeric_value,
       LEFT(t.text_value, 55) AS equation_preview, t.review_status
FROM carbon.species_traits t
JOIN carbon.species sp ON sp.species_id = t.species_id
ORDER BY sp.common_name, t.trait_name
LIMIT 8;
