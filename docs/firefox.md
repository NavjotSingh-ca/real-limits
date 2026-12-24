# Firefox: default limits, tested

> Measured 2026-12-23 by running the program until it broke. Headless, fresh profile.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest cookie

**4,096 characters** in version 162.0.
Past that: No error. The cookie was not saved. **This one is silent.**

- Counted: Characters in the name and value together, without the = sign.

## Longest cookie attribute

**1,024 characters** in version 162.0.
Past that: No error. The path was ignored, so the cookie went to the whole site. **This one is silent.**

- Counted: Characters in the Path attribute.

## Cookies per site

**180 cookies** in version 162.0.
Past that: No error. Only 150 of 181 cookies were kept. **This one is silent.**

- Counted: Cookies one site can keep at the same time.
- Setting: network.cookie.maxPerHost (180)
- Note: Cookie number 181 makes the browser throw away the ones that were not used for the longest time, until 150 are left. A login cookie can be among them.

## Longest cookie lifetime

**400 days** in version 162.0.
Past that: No error. It was shortened to 400 days. **This one is silent.**

- Counted: Days set with Max-Age.

## localStorage size

**5,242,880 characters** in version 162.0. (5 MB)
Past that: QuotaExceededError: The quota has been exceeded.

- Counted: Characters in all keys and values of one origin (scheme, host and port) together.
- Note: Counted in characters, not bytes.

## sessionStorage size

**5,242,880 characters** in version 162.0. (5 MB)
Past that: QuotaExceededError: The quota has been exceeded.

- Counted: Characters in all keys and values together.

## Longest URL in fetch()

**1,048,572 characters** in version 162.0. (1024 KB)
Past that: TypeError: Window.fetch: … is not a valid URL.

- Counted: Characters in the whole URL, https:// and host included.

## Longest page address

**1,048,572 characters** in version 162.0. (1024 KB)
Past that: The page does not open, because Firefox does not accept the address as a valid URL.

- Counted: Characters in the whole URL when opening a page.
- Elsewhere: [Codemia](https://codemia.io/knowledge-hub/path/What-is-the-maximum-length-of-a-URL-in-different-browsers) says 65,536 characters (too low).
- Elsewhere: [BloggersPassion](https://bloggerspassion.com/maximum-url-limit-seo/) says 65,536 characters (too low).

## Largest request header in fetch()

**No limit found up to 33,554,432 characters** in version 162.0.

- Counted: Characters in one header's value.

## Largest response header a page can receive

**393,111 characters** in version 162.0. (about 383.9 KB)
Past that: TypeError: NetworkError when attempting to fetch resource.

- Counted: Characters in one header's value.

## Redirects followed by fetch()

**20 redirects** in version 162.0.
Past that: TypeError: NetworkError when attempting to fetch resource.

- Counted: Redirects in a row that still end in an answer.

## Redirects followed when opening a page

**20 redirects** in version 162.0.
Past that: The browser shows an error page (redirectLoop).

- Counted: Redirects in a row that still end in a page.

## navigator.sendBeacon() size

**No limit found up to 16,777,216 characters** in version 162.0.

- Counted: Characters of text in one beacon.
- Note: Chromium stops at 65,536, so keep beacons under that.

## fetch() with keepalive: body size

**65,536 bytes** in version 162.0. (64 KB)
Past that: TypeError: NetworkError when attempting to fetch resource.

- Counted: Bytes in the body.

## Requests at the same time to one host (HTTP/1.1)

**6 requests** in version 162.0.
Past that: Further requests wait in a queue.

- Counted: Requests in progress at once.

## Open WebSockets to one host

**200 sockets** in version 162.0.
Past that: 1000 of 1200 sockets failed to open.

- Counted: Sockets open at once.

## Resource timing entries

**250 entries** in version 162.0.
Past that: No error. Later requests are not recorded. **This one is silent.**

- Counted: Requests recorded by performance.getEntriesByType('resource').

## Pages in the history

**50 entries** in version 162.0.
Past that: No error. The oldest entry is forgotten. **This one is silent.**

- Counted: Largest value of history.length.

## history.pushState() calls in a burst

**No limit found up to 1,500 calls** in version 162.0.

- Counted: Calls in one go that still change the address.

## Nesting of HTML elements

**512 levels** in version 162.0.
Past that: No error. Only 512 levels were nested, the rest became siblings. **This one is silent.**

- Counted: Elements inside each other in parsed HTML.

## iframes on one page

**No limit found up to 1,300 iframes** in version 162.0.

- Counted: iframes that get a working window.

## Tallest element

**17,844,342 pixels** in version 162.0.
Past that: No error. It is drawn 17844340px tall. **This one is silent.**

- Counted: Height in CSS pixels.
- Note: It is not the same each time Firefox starts. To be safe, stay under 17,800,000. Measured twice: 17,844,342 and 17,895,692. The lower one is shown.

## Highest z-index

**2,147,483,647** in version 162.0.
Past that: No error. It becomes 2147483647. **This one is silent.**

- Counted: The CSS z-index value.

## Widest canvas

**65,535 pixels** in version 162.0.
Past that: NS_ERROR_FAILURE when the page draws on it or reads it.

- Counted: Pixels, with a height of 1.

## Tallest canvas

**65,535 pixels** in version 162.0.
Past that: NS_ERROR_FAILURE when the page draws on it or reads it.

- Counted: Pixels, with a width of 1.

## Largest square canvas

**23,168 pixels** in version 162.0.
Past that: NS_ERROR_FAILURE when the page draws on it or reads it.

- Counted: Pixels along one side.

## Longest setTimeout() delay

**2,147,483,647 milliseconds** in version 162.0. (about 24.8 days)
Past that: No error. It fires immediately. **This one is silent.**

- Counted: Milliseconds. The limit is about 24.8 days.
- Note: 2,147,483,647 ms is about 24.8 days. One more and it runs straight away.

## Longest string

**1,073,741,822 characters** in version 162.0. (1024 MB)
Past that: RangeError: repeat count must be less than infinity and not overflow maximum string size.

- Counted: Characters (UTF-16 units).

## crypto.getRandomValues() size

**65,536 bytes** in version 162.0. (64 KB)
Past that: QuotaExceededError: Crypto.getRandomValues: getRandomValues can only generate maximum 65536 bytes.

- Counted: Bytes in one call.

## Arguments when spreading an array

**500,000 arguments** in version 162.0.
Past that: RangeError: too many function arguments.

- Counted: Items in Math.max(...array). Depends on how much stack is already in use.

## Largest BigInt

**1,048,576 bits** in version 162.0.
Past that: RangeError: BigInt is too large to allocate.

- Counted: Bits.

## Recursion depth

**30,913 calls** in version 162.0.
Past that: InternalError: too much recursion.

- Counted: Calls of a tiny function inside itself. Real functions use more stack, so expect less.
- Note: Measured twice: 30,913 and 34,604. The lower one is shown.

## Entries in a Map

**No limit found up to 40,000,000 entries** in version 162.0.

- Counted: Entries in one Map.

## JSON.parse() nesting

**No limit found up to 4,194,304 levels** in version 162.0.

- Counted: Arrays inside each other, with one number in the innermost.
