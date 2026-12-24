# NestJS: default limits, tested

> Measured 2026-12-24 by running the program until it broke. A controller on the default Express platform. No body options.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest JSON body

**102,400 bytes** in version 12.7.6. (100 KB)
Past that: HTTP 413 {"statusCode":413,"message":"request entity too large"}.

- Counted: Bytes in the whole JSON body.
- Setting: limit ('100kb'), from Express
- Versions: 12.7.6 (npm): 102,400; 12.7.4 (npm): 102,400

Fix, tested with 5,242,880:

```ts
const app = await NestFactory.create<NestExpressApplication>(AppModule);
app.useBodyParser('json', { limit: '10mb' });
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Largest form body (urlencoded)

**102,400 bytes** in version 12.7.6. (100 KB)
Past that: HTTP 413 {"statusCode":413,"message":"request entity too large"}.

- Counted: Bytes in the whole form body.
- Setting: limit ('100kb'), from Express
- Versions: 12.7.6 (npm): 102,400; 12.7.4 (npm): 102,400

Fix, tested with 5,242,880:

```ts
const app = await NestFactory.create<NestExpressApplication>(AppModule);
app.useBodyParser('urlencoded', { limit: '10mb', extended: true });
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Form fields

**1,000 fields** in version 12.7.6.
Past that: HTTP 413 {"statusCode":413,"message":"too many parameters"}.

- Counted: Fields in one urlencoded form.
- Setting: parameterLimit (1000), from Express
- Versions: 12.7.6 (npm): 1,000; 12.7.4 (npm): 1,000

Fix, tested with 5,000:

```ts
const app = await NestFactory.create<NestExpressApplication>(AppModule);
app.useBodyParser('urlencoded', { extended: true, parameterLimit: 10000 });
```

Before you use it: More parts mean more work per request, which can be used to keep a server busy. Raise it only as far as you need.
