A SQL injection is a vulnerability involving user input. If a user's input is concatenated internally then additional clauses could be inserted such '-- which would turn the remaining statement into a comment or 'OR 1=1 which always returns True. This can allow sensitive or private data to be accessed which couldn't otherwise. 



For example, on a login screen a valid input would be Name:Anon Password:123456 which would produce Select \* From tableName WHERE Name='Anon' AND Password='123456'. However, an injection might be Password:123456' OR 1=1-- which produces SELECT \* FROM tableName WHERE Name='Anon' AND Password='123456' OR 1=1--... which always results to True and returns all wors. 



To stop this, one should use parameterised queries. The query structure is sent to the database first, and the user's input is sent separately as data. The database never treats the input as SQL code, so a ' is just a character in the value.

