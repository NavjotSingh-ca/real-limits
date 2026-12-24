# Tomcat: default limits, tested

> Measured 2026-12-23 by running the program until it broke. One plain HTTP connector with no attributes set.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**8,158 characters** in version 10.1.63.
Past that: HTTP 400 Bad Request.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: maxHttpRequestHeaderSize (8192)

Fix, tested with 50,000:

```xml
<Connector port="8080" protocol="HTTP/1.1"
           maxHttpRequestHeaderSize="65536" />
```

Before you use it: Add the attribute to the Connector you already have in conf/server.xml. Every request may now use up to this much memory, so raise it only as far as you need.

## Largest single request header

**8,147 characters** in version 10.1.63.
Past that: HTTP 400 Bad Request.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: maxHttpRequestHeaderSize (8192)

Fix, tested with 50,000:

```xml
<Connector port="8080" protocol="HTTP/1.1"
           maxHttpRequestHeaderSize="65536" />
```

Before you use it: Add the attribute to the Connector you already have in conf/server.xml. Every request may now use up to this much memory, so raise it only as far as you need.

## All request headers together

**8,174 bytes** in version 10.1.63.
Past that: HTTP 400 Bad Request.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Setting: maxHttpRequestHeaderSize (8192)

Fix, tested with 50,000:

```xml
<Connector port="8080" protocol="HTTP/1.1"
           maxHttpRequestHeaderSize="65536" />
```

Before you use it: Add the attribute to the Connector you already have in conf/server.xml. Every request may now use up to this much memory, so raise it only as far as you need.

## Number of request headers

**100 headers** in version 10.1.63.
Past that: HTTP 400 Bad Request.

- Counted: Header lines in one request, Host included.
- Setting: maxHeaderCount (100)

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 10.1.63.

- Counted: Bytes in one POST body.

## Idle time before a connection is closed

**60 seconds** in version 10.1.63.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: connectionTimeout (60000)
- Note: The server.xml that comes with Tomcat sets 20 seconds instead.

## Time allowed to finish sending headers

**60 seconds** in version 10.1.63.
Past that: The connection is closed.

- Counted: Seconds from connecting until the server gives up on headers that never finish.
- Setting: connectionTimeout (60000)
- Note: The server.xml that comes with Tomcat sets 20 seconds instead.

## Requests per connection

**100 requests** in version 10.1.63.
Past that: The connection is closed after the answer.

- Counted: Requests one connection gets before the server closes it.
- Setting: maxKeepAliveRequests (100)

## Form fields

**10,000 fields** in version 10.1.63.
Past that: No error. The app saw 10000 of 10001. Tomcat writes one line to its log the first time, and nothing after that. **This one is silent.**

- Counted: Fields in one form.
- Setting: maxParameterCount (10000 in this version)
- Note: The server.xml that comes with Tomcat 10.1 sets 1,000 instead. Extra fields vanish. Your code can ask: request.getAttribute("org.apache.catalina.parameter_parse_failed") is then true.

Fix, tested with 20,000:

```xml
<Connector port="8080" protocol="HTTP/1.1"
           maxParameterCount="50000" />
```

Before you use it: Add the attribute to the Connector you already have in conf/server.xml. More parts mean more work per request, which can be used to keep a server busy. Raise it only as far as you need.

## Largest form body (urlencoded)

**2,097,152 bytes** in version 10.1.63. (2 MB)
Past that: No error. getParameter() returns nothing. Nothing is logged. Only a request attribute tells, see the note. **This one is silent.**

- Counted: Bytes in the whole form body.
- Setting: maxPostSize (2097152)
- Note: getParameter() returns null as if the field was never sent, and nothing is logged. Your code can ask: request.getAttribute("org.apache.catalina.parameter_parse_failed") is then true.

Fix, tested with 5,242,880:

```xml
<Connector port="8080" protocol="HTTP/1.1"
           maxPostSize="10485760" />
```

Before you use it: Add the attribute to the Connector you already have in conf/server.xml. The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.
