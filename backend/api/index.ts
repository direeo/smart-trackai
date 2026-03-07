import { NestFactory } from '@nestjs/core';
import { AppModule } from '../src/app.module';
import { ExpressAdapter } from '@nestjs/platform-express';
import express from 'express';
import serverlessExpress from 'serverless-http';
import { ValidationPipe } from '@nestjs/common';

let cachedServer: any;

async function bootstrap() {
    if (!cachedServer) {
        const expressApp = express();
        const nestApp = await NestFactory.create(
            AppModule,
            new ExpressAdapter(expressApp),
        );

        const allowedOrigins = process.env.ALLOWED_ORIGINS
            ? process.env.ALLOWED_ORIGINS.split(',')
            : ['http://localhost:3000', 'http://localhost:3001', 'https://smarttrackai.vercel.app'];

        nestApp.enableCors({
            origin: allowedOrigins,
            credentials: true,
        });
        nestApp.useGlobalPipes(new ValidationPipe({ transform: true }));

        await nestApp.init();
        cachedServer = serverlessExpress(expressApp);
    }
    return cachedServer;
}

export default async (req: any, res: any) => {
    const server = await bootstrap();
    return server(req, res);
};
