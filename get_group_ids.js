// get_group_ids.js
const { Client, LocalAuth } = require('whatsapp-web.js');
const qrcode = require('qrcode-terminal');

const client = new Client({
    authStrategy: new LocalAuth(),
    puppeteer: {
        headless: true,
        args: ['--no-sandbox', '--disable-setuid-sandbox']
    }
});

client.on('qr', qr => {
    console.log('📱 Scan this QR code to log in:');
    qrcode.generate(qr, { small: true });
});

client.on('ready', async () => {
    console.log('✅ WhatsApp client is ready! Fetching groups...');
    const chats = await client.getChats();

    const groups = chats.filter(c => c.isGroup);
    console.log(`\n📋 Found ${groups.length} groups:\n`);

    groups.forEach((g, i) => {
        console.log(`${i + 1}. ${g.name}`);
        console.log(`   ID: ${g.id._serialized}`);
        console.log('----------------------');
    });

    console.log("\n💡 Copy the ID of the group you want and set it using:");
    console.log("fly secrets set TARGET_GROUP_ID='<group-id>'\n");

    process.exit(0);
});

client.initialize();
