import { PrismaClient } from '.prisma/client';

const prisma = new PrismaClient();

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
        // Create organization
        const org = await prisma.organization.upsert({
            where: { name: company.name },
            update: {},
            create: {
                name: company.name,
                isActive: true,
            },
        });
        console.log(`✅ Created company: ${org.name}`);

        // Create teams for this organization
        for (const teamName of company.teams) {
            const team = await prisma.team.upsert({
                where: {
                    name_organizationId: {
                        name: teamName,
                        organizationId: org.id,
                    },
                },
                update: {},
                create: {
                    name: teamName,
                    organizationId: org.id,
                },
            });
            console.log(`   └── Team: ${team.name}`);
        }
        console.log('');
    }

    console.log('✅ Seeding complete!');
    console.log(`   ${companies.length} companies`);
    console.log(`   ${companies.reduce((sum, c) => sum + c.teams.length, 0)} teams`);
}

seed()
    .catch((e) => {
        console.error('❌ Seeding failed:', e);
        process.exit(1);
    })
    .finally(async () => {
        await prisma.$disconnect();
    });
