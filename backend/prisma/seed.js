require('dotenv').config();

const { Pool } = require('pg');
const { PrismaPg } = require('@prisma/adapter-pg');
const { PrismaClient } = require('.prisma/client');

const pool = new Pool({ connectionString: process.env.DATABASE_URL });
const adapter = new PrismaPg(pool);
const prisma = new PrismaClient({ adapter });

const companies = [
    {
        name: 'Covenant University',
        teams: ['Academic Affairs', 'Student Affairs', 'IT Services', 'Finance', 'Human Resources'],
    },
    {
        name: 'Quidax',
        teams: ['Engineering', 'Product', 'Design', 'Operations', 'Customer Success'],
    },
    {
        name: 'Fundquest',
        teams: ['Investment', 'Risk Management', 'Client Services', 'Technology', 'Compliance'],
    },
    {
        name: 'Paystack',
        teams: ['Backend Engineering', 'Frontend Engineering', 'DevOps', 'Product', 'Growth'],
    },
    {
        name: 'Flutterwave',
        teams: ['Payments', 'Engineering', 'Business Development', 'Legal', 'Marketing'],
    },
    {
        name: 'Andela',
        teams: ['Talent Operations', 'Engineering', 'Learning', 'People Ops', 'Sales'],
    },
];

async function seed() {
    console.log('🌱 Seeding database...\n');

    for (const company of companies) {
        // Create or find organization
        let org = await prisma.organization.findUnique({
            where: { name: company.name },
        });

        if (!org) {
            org = await prisma.organization.create({
                data: {
                    name: company.name,
                    isActive: true,
                },
            });
            console.log(`✅ Created company: ${org.name}`);
        } else {
            console.log(`📌 Company exists: ${org.name}`);
        }

        // Create teams for this organization
        for (const teamName of company.teams) {
            const existing = await prisma.team.findUnique({
                where: {
                    name_organizationId: {
                        name: teamName,
                        organizationId: org.id,
                    },
                },
            });

            if (!existing) {
                await prisma.team.create({
                    data: {
                        name: teamName,
                        organizationId: org.id,
                    },
                });
                console.log(`   └── Created team: ${teamName}`);
            } else {
                console.log(`   └── Team exists: ${teamName}`);
            }
        }
        console.log('');
    }

    // Count results
    const orgCount = await prisma.organization.count();
    const teamCount = await prisma.team.count();

    console.log('✅ Seeding complete!');
    console.log(`   ${orgCount} companies`);
    console.log(`   ${teamCount} teams`);
}

seed()
    .catch((e) => {
        console.error('❌ Seeding failed:', e);
        process.exit(1);
    })
    .finally(async () => {
        await pool.end();
    });
