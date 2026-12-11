# DBMS - Unit 4: Normalization (sample notes)

Normalization organises tables to reduce redundancy and avoid update, insert and delete anomalies.

## Functional dependency
A -> B means the value of A decides the value of B. Example: RollNo -> StudentName.

## 1NF (First Normal Form)
Every column holds atomic (single) values; no repeating groups.
Example: a Phone column with "98480, 99490" breaks 1NF. Split it into separate rows.

## 2NF (Second Normal Form)
Table is in 1NF and no non-key column depends on only part of a composite key (no partial dependency).
Example: in (RollNo, CourseId) -> CourseName, CourseName depends only on CourseId, so move it to a Course table.

## 3NF (Third Normal Form)
Table is in 2NF and no non-key column depends on another non-key column (no transitive dependency).
Example: RollNo -> DeptId -> DeptName. Move DeptName into a Department table.

## BCNF (Boyce-Codd Normal Form)
For every functional dependency X -> Y, X must be a super key. BCNF is a stricter form of 3NF.
