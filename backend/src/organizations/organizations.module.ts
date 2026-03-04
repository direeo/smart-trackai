import { Module } from '@nestjs/common';
import { OrganizationsController } from './organizations.controller';
import { PrismaModule } from '../prisma/prisma.module';

@Module({
    imports: [PrismaModule],
    controllers: [OrganizationsController],
})
export class OrganizationsModule { }
