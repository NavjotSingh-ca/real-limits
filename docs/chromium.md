# Chromium: default limits, tested

> Measured 2026-12-23 by running the program until it broke. Headless, fresh profile. Chrome, Edge, Brave and Opera are built on it.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest cookie

**4,096 characters** in version 161.0.8219.4.
Past that: No error. The cookie was not saved. **This one is silent.**

- Counted: Characters in the name and value together, without the = sign.
- Versions: 161.0.8219.4 (Playwright build): 4,096; 158.0.8127.107 (Playwright build): 4,096
- Note: Counted in bytes: an accented letter takes 2, an emoji 4.

## Longest cookie attribute

**1,024 characters** in version 161.0.8219.4.
Past that: No error. The path was ignored, so the cookie went to the whole site. **This one is silent.**

- Counted: Characters in the Path attribute.
- Versions: 161.0.8219.4 (Playwright build): 1,024; 158.0.8127.107 (Playwright build): 1,024

## Cookies per site

**180 cookies** in version 161.0.8219.4.
Past that: No error. Only 150 of 181 cookies were kept. **This one is silent.**

- Counted: Cookies one site can keep at the same time.
- Versions: 161.0.8219.4 (Playwright build): 180; 158.0.8127.107 (Playwright build): 180
- Note: Cookie number 181 makes the browser throw away the ones that were not used for the longest time, until 150 are left. A login cookie can be among them.
- Elsewhere: [Sorumatik](https://en.sorumatik.co/t/maximum-size-of-a-cookie/177128) says 20 to 50 (too low).
- Elsewhere: [Flowsery](https://flowsery.com/blog/cookie-size-limit) says 180, then purged to 150 (matches).

## Longest cookie lifetime

**400 days** in version 161.0.8219.4.
Past that: No error. It was shortened to 400 days. **This one is silent.**

- Counted: Days set with Max-Age.
- Versions: 161.0.8219.4 (Playwright build): 400; 158.0.8127.107 (Playwright build): 400

## localStorage size

**5,242,880 characters** in version 161.0.8219.4. (5 MB)
Past that: QuotaExceededError: Failed to execute 'setItem' on 'Storage': Setting the value of 'k' exceeded the quota.

- Counted: Characters in all keys and values of one origin (scheme, host and port) together.
- Versions: 161.0.8219.4 (Playwright build): 5,242,880; 158.0.8127.107 (Playwright build): 5,242,880
- Note: Counted in characters, not bytes. That is 5 MB of English text by one count and 10 MB in memory by another, which is why guides disagree.

## sessionStorage size

**5,242,880 characters** in version 161.0.8219.4. (5 MB)
Past that: QuotaExceededError: Failed to execute 'setItem' on 'Storage': Setting the value of 'k' exceeded the quota.

- Counted: Characters in all keys and values together.
- Versions: 161.0.8219.4 (Playwright build): 5,242,880; 158.0.8127.107 (Playwright build): 5,242,880

## Longest URL in fetch()

**2,097,152 characters** in version 161.0.8219.4. (2 MB)
Past that: TypeError: Failed to fetch.

- Counted: Characters in the whole URL, https:// and host included.
- Versions: 161.0.8219.4 (Playwright build): 2,097,152; 158.0.8127.107 (Playwright build): 2,097,152

## Longest page address

**2,097,152 characters** in version 161.0.8219.4. (2 MB)
Past that: The page does not open (net::ERR_ABORTED).

- Counted: Characters in the whole URL when opening a page.
- Versions: 161.0.8219.4 (Playwright build): 2,097,152; 158.0.8127.107 (Playwright build): 2,097,152
- Elsewhere: [Baeldung](https://www.baeldung.com/cs/max-url-length) says 2,048 characters (too low).
- Elsewhere: [TechDepot](https://techdepot.blog/maximum-url-length-guide) says 32,767 characters (too low).

## Largest request header in fetch()

**No limit found up to 33,554,432 characters** in version 161.0.8219.4.

- Counted: Characters in one header's value.
- Versions: 161.0.8219.4 (Playwright build): no limit up to 33,554,432; 158.0.8127.107 (Playwright build): no limit up to 33,554,432

## Largest response header a page can receive

**262,039 characters** in version 161.0.8219.4. (about 255.9 KB)
Past that: TypeError: Failed to fetch.

- Counted: Characters in one header's value.
- Versions: 161.0.8219.4 (Playwright build): 262,039; 158.0.8127.107 (Playwright build): 262,039

## Redirects followed by fetch()

**20 redirects** in version 161.0.8219.4.
Past that: TypeError: Failed to fetch.

- Counted: Redirects in a row that still end in an answer.
- Versions: 161.0.8219.4 (Playwright build): 20; 158.0.8127.107 (Playwright build): 20

## Redirects followed when opening a page

**19 redirects** in version 161.0.8219.4.
Past that: net::ERR_TOO_MANY_REDIRECTS.

- Counted: Redirects in a row that still end in a page.
- Versions: 161.0.8219.4 (Playwright build): 19; 158.0.8127.107 (Playwright build): 19
- Note: One fewer than fetch(), which follows 20.

## navigator.sendBeacon() size

**65,536 characters** in version 161.0.8219.4. (64 KB)
Past that: sendBeacon() returns false and sends nothing.

- Counted: Characters of text in one beacon.
- Versions: 161.0.8219.4 (Playwright build): 65,536; 158.0.8127.107 (Playwright build): 65,536

## fetch() with keepalive: body size

**65,536 bytes** in version 161.0.8219.4. (64 KB)
Past that: TypeError: Failed to fetch.

- Counted: Bytes in the body.
- Versions: 161.0.8219.4 (Playwright build): 65,536; 158.0.8127.107 (Playwright build): 65,536

## Requests at the same time to one host (HTTP/1.1)

**6 requests** in version 161.0.8219.4.
Past that: Further requests wait in a queue.

- Counted: Requests in progress at once.
- Versions: 161.0.8219.4 (Playwright build): 6; 158.0.8127.107 (Playwright build): 6

## Open WebSockets to one host

**255 sockets** in version 161.0.8219.4.
Past that: 945 of 1200 sockets failed to open.

- Counted: Sockets open at once.
- Versions: 161.0.8219.4 (Playwright build): 255; 158.0.8127.107 (Playwright build): 255

## Resource timing entries

**250 entries** in version 161.0.8219.4.
Past that: No error. Later requests are not recorded. **This one is silent.**

- Counted: Requests recorded by performance.getEntriesByType('resource').
- Versions: 161.0.8219.4 (Playwright build): 250; 158.0.8127.107 (Playwright build): 250

## Pages in the history

**50 entries** in version 161.0.8219.4.
Past that: No error. The oldest entry is forgotten. **This one is silent.**

- Counted: Largest value of history.length.
- Versions: 161.0.8219.4 (Playwright build): 50; 158.0.8127.107 (Playwright build): 50

## history.pushState() calls in a burst

**200 calls** in version 161.0.8219.4.
Past that: No error. The call does nothing. Only the browser console shows a warning. **This one is silent.**

- Counted: Calls in one go that still change the address.
- Versions: 161.0.8219.4 (Playwright build): 200; 158.0.8127.107 (Playwright build): 200
- Note: Further calls work again after some time.

## Nesting of HTML elements

**512 levels** in version 161.0.8219.4.
Past that: No error. Only 512 levels were nested, the rest became siblings. **This one is silent.**

- Counted: Elements inside each other in parsed HTML.
- Versions: 161.0.8219.4 (Playwright build): 512; 158.0.8127.107 (Playwright build): 512

## iframes on one page

**1,000 iframes** in version 161.0.8219.4.
Past that: No error. The iframe has no window. **This one is silent.**

- Counted: iframes that get a working window.
- Versions: 161.0.8219.4 (Playwright build): 1,000; 158.0.8127.107 (Playwright build): 1,000

## Tallest element

**33,554,428 pixels** in version 161.0.8219.4.
Past that: No error. Anything taller is drawn at this height. **This one is silent.**

- Counted: Height in CSS pixels.
- Versions: 161.0.8219.4 (Playwright build): 33,554,428; 158.0.8127.107 (Playwright build): 33,554,428

## Highest z-index

**2,147,483,647** in version 161.0.8219.4.
Past that: No error. It becomes 2147483647. **This one is silent.**

- Counted: The CSS z-index value.
- Versions: 161.0.8219.4 (Playwright build): 2,147,483,647; 158.0.8127.107 (Playwright build): 2,147,483,647

## Widest canvas

**65,535 pixels** in version 161.0.8219.4.
Past that: No error. The canvas stays blank. **This one is silent.**

- Counted: Pixels, with a height of 1.
- Versions: 161.0.8219.4 (Playwright build): 65,535; 158.0.8127.107 (Playwright build): 65,535

## Tallest canvas

**65,535 pixels** in version 161.0.8219.4.
Past that: No error. The canvas stays blank. **This one is silent.**

- Counted: Pixels, with a width of 1.
- Versions: 161.0.8219.4 (Playwright build): 65,535; 158.0.8127.107 (Playwright build): 65,535

## Largest square canvas

**16,384 pixels** in version 161.0.8219.4.
Past that: No error. The canvas stays blank. **This one is silent.**

- Counted: Pixels along one side.
- Versions: 161.0.8219.4 (Playwright build): 16,384; 158.0.8127.107 (Playwright build): 16,384

## Longest setTimeout() delay

**2,147,483,647 milliseconds** in version 161.0.8219.4. (about 24.8 days)
Past that: No error. It fires immediately. **This one is silent.**

- Counted: Milliseconds. The limit is about 24.8 days.
- Versions: 161.0.8219.4 (Playwright build): 2,147,483,647; 158.0.8127.107 (Playwright build): 2,147,483,647
- Note: 2,147,483,647 ms is about 24.8 days. One more and it runs straight away.

## Longest string

**536,870,888 characters** in version 161.0.8219.4. (512 MB)
Past that: RangeError: Invalid string length.

- Counted: Characters (UTF-16 units).
- Versions: 161.0.8219.4 (Playwright build): 536,870,888; 158.0.8127.107 (Playwright build): 536,870,888

## crypto.getRandomValues() size

**65,536 bytes** in version 161.0.8219.4. (64 KB)
Past that: QuotaExceededError: Failed to execute 'getRandomValues' on 'Crypto': The ArrayBufferView's byte length (65537) exceeds the number of bytes of entropy available via this API (65536).

- Counted: Bytes in one call.
- Versions: 161.0.8219.4 (Playwright build): 65,536; 158.0.8127.107 (Playwright build): 65,536

## Arguments when spreading an array

**124,535 arguments** in version 161.0.8219.4.
Past that: RangeError: Maximum call stack size exceeded.

- Counted: Items in Math.max(...array). Depends on how much stack is already in use.
- Versions: 161.0.8219.4 (Playwright build): 124,535; 158.0.8127.107 (Playwright build): 124,579

## Largest BigInt

**1,073,741,760 bits** in version 161.0.8219.4.
Past that: RangeError: Maximum BigInt size exceeded.

- Counted: Bits.
- Versions: 161.0.8219.4 (Playwright build): 1,073,741,760; 158.0.8127.107 (Playwright build): 1,073,741,760

## Recursion depth

**18,298 calls** in version 161.0.8219.4.
Past that: RangeError: Maximum call stack size exceeded.

- Counted: Calls of a tiny function inside itself. Real functions use more stack, so expect less.
- Versions: 161.0.8219.4 (Playwright build): 18,298; 158.0.8127.107 (Playwright build): 12,459

## Entries in a Map

**16,777,216 entries** in version 161.0.8219.4.
Past that: RangeError: Map maximum size exceeded.

- Counted: Entries in one Map.
- Versions: 161.0.8219.4 (Playwright build): 16,777,216; 158.0.8127.107 (Playwright build): 16,777,216

## JSON.parse() nesting

**No limit found up to 4,194,304 levels** in version 161.0.8219.4.

- Counted: Arrays inside each other, with one number in the innermost.
- Versions: 161.0.8219.4 (Playwright build): no limit up to 4,194,304; 158.0.8127.107 (Playwright build): no limit up to 4,194,304
