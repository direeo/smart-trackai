import { Module } from '@nestjs/common';
import { KPIsController } from './kpis.controller';
import { KPIsService } from './kpis.service';

@Module({
    controllers: [KPIsController],
    providers: [KPIsService],
    exports: [KPIsService],
})
export class KPIsModule { }
