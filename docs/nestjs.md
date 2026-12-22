# NestJS: default limits, tested

> Measured 2026-12-21 by running the program until it broke. A controller on the default Express platform. No body options.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest JSON body

**102,400 bytes** in version 12.7.4. (100 KB)
Past that: HTTP 413 {"statusCode":413,"message":"request entity too large"}.

- Counted: Bytes in the whole JSON body.
- Setting: limit ('100kb'), from Express

Fix, tested with 5,242,880:

```ts
const app = await NestFactory.create<NestExpressApplication>(AppModule);
app.useBodyParser('json', { limit: '10mb' });
```

## Largest form body (urlencoded)

**102,400 bytes** in version 12.7.4. (100 KB)
Past that: HTTP 413 {"statusCode":413,"message":"request entity too large"}.

- Counted: Bytes in the whole form body.
- Setting: limit ('100kb'), from Express

Fix, tested with 5,242,880:

```ts
const app = await NestFactory.create<NestExpressApplication>(AppModule);
app.useBodyParser('urlencoded', { limit: '10mb', extended: true });
```

## Form fields

**1,000 fields** in version 12.7.4.
Past that: HTTP 413 {"statusCode":413,"message":"too many parameters"}.

- Counted: Fields in one urlencoded form.
- Setting: parameterLimit (1000), from Express

Fix, tested with 5,000:

```ts
const app = await NestFactory.create<NestExpressApplication>(AppModule);
app.useBodyParser('urlencoded', { extended: true, parameterLimit: 10000 });
```
