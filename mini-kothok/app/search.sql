-- $1 question, $2 question vector, $3 knowledge release. RLS limits the rows to one workspace.
WITH by_meaning AS (
    SELECT id, 1 - (embedding <=> $2::text::vector) AS cosine,
           row_number() OVER (ORDER BY embedding <=> $2::text::vector, id) AS rank
    FROM chunk
    WHERE review_status = 'approved'
      AND release_from <= $3 AND (release_to IS NULL OR release_to > $3)
    ORDER BY rank LIMIT 20
),
by_letters AS (
    SELECT id, word_similarity($1, content) AS letters,
           row_number() OVER (ORDER BY word_similarity($1, content) DESC, id) AS rank
    FROM chunk
    WHERE review_status = 'approved' AND $1 <% content
      AND release_from <= $3 AND (release_to IS NULL OR release_to > $3)
    ORDER BY rank LIMIT 20
)
SELECT c.source_id, s.title, c.content,
       coalesce(m.cosine, 0) AS cosine,
       coalesce(l.letters, 0) AS letters,
       coalesce(1.0 / (60 + m.rank), 0) + coalesce(1.0 / (60 + l.rank), 0) AS rrf
FROM by_meaning m
FULL JOIN by_letters l USING (id)
JOIN chunk c USING (id)
JOIN source s ON s.id = c.source_id
ORDER BY rrf DESC, c.id
LIMIT 5
