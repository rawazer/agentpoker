// whatsapp_listener.js
const { Client, LocalAuth } = require('whatsapp-web.js');
const qrcode = require('qrcode-terminal');
const axios = require('axios');

// === CONFIGURATION ===
const FLASK_ENDPOINT = process.env.FLASK_ENDPOINT;
const TARGET_GROUP_ID = process.env.TARGET_GROUP_ID; // set via fly secrets
const TAGS = ["#table"]; // messages must contain one of these

// === INITIALIZE CLIENT ===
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

client.on('ready', () => {
    console.log('✅ WhatsApp client is ready!');
});

// === HANDLERS ===

// Messages from *others*
client.on('message', async msg => {
    if (!msg.isGroup) return; // ignore private messages
    await handleMessage(msg);
});

// Messages sent *by you*
client.on('message_create', async msg => {
    if (!msg.fromMe) return; // ignore others here
    if (!msg.isGroup) return;
    await handleMessage(msg);
});

// === MAIN LOGIC ===
async function handleMessage(msg) {
    try {
        if (!TARGET_GROUP_ID) {
            console.error("❌ TARGET_GROUP_ID not set! Use: fly secrets set TARGET_GROUP_ID='1234-5678@g.us'");
            return;
        }

        if (msg.from !== TARGET_GROUP_ID) return; // ignore other groups

        const body = msg.body.trim();

        // Check for tag
        const containsTag = TAGS.some(tag => body.includes(tag));
        if (!containsTag) return; // ignore untagged messages

        console.log("📤 Sending tagged message to Flask:", body);

        const response = await axios.post(FLASK_ENDPOINT, { content: body });
        const replyText = response.data?.message || JSON.stringify(response.data);

        await msg.reply(replyText);
        console.log("✅ Response sent:", replyText);

    } catch (err) {
        console.error("❌ Error processing message:", err.message);
        try {
            await msg.reply("⚠️ There was an error processing your update.");
        } catch (_) {}
    }
}

client.initialize();
