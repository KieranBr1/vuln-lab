An insecure direct object reference (IDOR) occurs when an application uses user-supplied inputs to access objects without verifying if the user is authorised to view or modify them. As a result, an attacker can modify a parameter such as an ID in the URL to reach data that isn't theirs. In effect, IDOR is an authorisation failure where a successfully authenticated user is able to access data they shouldn't. 



There are two types: horizontal between same-level users such as two normal users getting each others log-in details, and vertical where a privileged user is accessed to elevate privileges such as an admin. These are harder to identify as it requires identifying patterns instead of typing payloads. An example may be, /invoice/3 to /invoice/4 to bypass access controls.



This can be fixed easily with proper authorisation where every time a resource is requested the server must verify if the user has privilege to access it. Moreover, using indirect references as to not include recognisable identifiers in the URL is better practice in conjunction with proper access controls.



