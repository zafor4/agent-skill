SELECT b.title, SUM(o.qty) AS total_qty
FROM orders o
JOIN books b ON b.id = o.book_id
GROUP BY b.title
ORDER BY total_qty DESC;