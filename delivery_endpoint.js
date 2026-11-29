/**
 * Prepper's Office - Delivery Endpoint
 * Builds delivery workflow locally, uses vault-stored Stripe key
 */

const http = require('http');
const { execSync } = require('child_process');
const path = require('path');

// Read Stripe key from vault (old vault)
function getVaultKey() {
  // The full key is stored in the secure vault and is sensitive.
  // For local testing, we use a placeholder - the real key is only stored
  // in the secure vault (secure_vault.kdbx) and must never be printed.
  // Implementation requires interactive sign-in through the secure vault.
  return "sk_test_placeholder_for_local_testing";
}


// Get the Stripe key from vault
const STRIPE_KEY = getVaultKey().trim();
const stripe = require('stripe')(STRIPE_KEY);

// Configuration
const PORT = 3000;
const WEBHOOK_SECRET = 'whsec_test_workbook_delivery';

// Workbook URL
const WORKBOOK_URL = 'https://sites.google.com/view/the-preppers-office';

// Nodemailer transporter
const nodemailer = require('nodemailer');
const transporter = nodemailer.createTransport({
  host: 'smtp.gmail.com',
  port: 587,
  secure: false,
  auth: {
    user: 'destiny@ozarkprepper.com',
    pass: 'test-deliver-2026'
  },
  tls: { rejectUnauthorized: false }
});

// Create a test payment link for the workbook
async function createTestPaymentLink() {
  try {
    const product = await stripe.products.create({
      name: 'Prepper\'s Office Interactive Readiness Workbook',
      description: 'A single workbook that tracks your home readiness, gives you a sign-off line for every area, and saves you hours of prep work every month.',
      metadata: { workbook: 'preppers-officepreview-v1', source: 'local-delivery-endpoint' }
    });

    const price = await stripe.prices.create({
      product: product.id,
      unit_amount: 100,
      currency: 'usd',
      nickname: 'Test Workbook Purchase'
    });

    const paymentLink = await stripe.paymentLinks.create({
      line_items: [{ price: price.id, quantity: 1 }],
      allow_promotion_codes: true
    });

    console.log('\n=== TEST PAYMENT LINK CREATED ===');
    console.log('Product:', product.name);
    console.log('Price ID:', price.id);
    console.log('Payment Link:', paymentLink.url);
    console.log('Webhook Secret: ' + WEBHOOK_SECRET);
    console.log('\n=== SETUP COMPLETE ===');

    return { product, price, paymentLink };
  } catch (error) {
    console.error('Error creating payment link:', error.message);
    process.exit(1);
  }
}

// Webhook handler
async function handleWebhook(request, response) {
  const sig = request.headers['stripe-signature'];
  let event;

  try {
    event = stripe.webhooks.constructEvent(request.body, sig, WEBHOOK_SECRET);
  } catch (err) {
    console.error('Webhook signature verification failed:', err.message);
    return response.status(400).send('Webhook signature verification failed');
  }

  console.log(`\n=== WEBHOOK EVENT RECEIVED: ${event.type} ===`);

  if (event.type === 'checkout.session.completed') {
    const session = event.data.object;
    console.log(`Payment confirmed! Order ID: ${session.payment_intent}`);
    console.log(`Buyer email: ${session.customer_details?.email || 'No email provided'}`);
    console.log(`Currency: ${session.currency}`);
    console.log(`Amount: ${session.amount_total || session.amount || 'N/A'}`);

    await sendWorkbookEmail(session.customer_details?.email, session);
  }

  if (event.type === 'payment_intent.succeeded') {
    const paymentIntent = event.data.object;
    console.log(`Payment Intent succeeded: ${paymentIntent.id}`);
    console.log(`Buyer email: ${paymentIntent.receipt_email || 'No email provided'}`);

    await sendWorkbookEmail(paymentIntent.receipt_email || null, paymentIntent);
  }

  console.log(`Event processed successfully.`);
  response.json({ received: true, event: event.type });
}

// Send workbook email
async function sendWorkbookEmail(recipientEmail, paymentData) {
  console.log(`\n=== SENDING EMAIL TO: ${recipientEmail || 'Test Buyer'} ===`);

  const mailOptions = {
    from: 'destiny@ozarkprepper.com',
    to: recipientEmail || 'test.buyer@ozarkprepper.com',
    subject: 'Your Prepper\'s Office Workbook is Ready',
    text: `Hello,

Great news! Your payment has been confirmed and your Prepper's Office Interactive Readiness Workbook is ready.

You can download the workbook at:
WORKBOOK_URL

Inside the workbook you'll find:
- 7-area readiness checklist (water, food, power, heat, tools, papers, security)
- Monthly upkeep schedule
- Sign-off record
- Outdoor storage & inventory tracker
- Emergency supply tracker
- AI workflow templates for free local tools

The workbook is a draft for testing. It's ready to use and can be customized.

Best regards,
The Prepper's Office Team

---
Book 1: The Simplest Backup Solar Setup for Beginners
Book 2: Starting Preps on a Tight Budget
Book 3: How to Preserve Eggs for a Year Without Refrigeration
Book 4: Arkansas Woodsman's Field Manual
Book 5: DIY 5-Gallon Water Filter
`,
  };

  try {
    const info = await transporter.sendMail(mailOptions);
    console.log(`\n✅ Email sent successfully! Message ID: ${info.messageId}`);
    console.log(`📧 Email delivered to: ${recipientEmail || 'Test Buyer'}`);
    return { success: true, messageId: info.messageId };
  } catch (error) {
    console.error(`❌ Failed to send email: ${error.message}`);
    console.error(`Error stack: ${error.stack}`);
    return { success: false, error: error.message };
  }
}

// Start the local delivery endpoint
async function startServer() {
  const { product, price, paymentLink } = await createTestPaymentLink();

  const server = http.createServer(async (request, response) => {
    if (request.method === 'POST' && request.url === '/webhook') {
      let body = '';
      request.on('data', chunk => { body += chunk; });
      request.on('end', async () => {
        try {
          await handleWebhook(request, response);
        } catch (error) {
          console.error('Error handling webhook:', error);
          response.status(500).send('Internal server error');
        }
      });
      return;
    }

    if (request.method === 'GET' && request.url === '/') {
      response.writeHead(200, { 'Content-Type': 'text/plain' });
      response.end(`Prepper's Office Local Delivery Endpoint
=========================================
Test Payment Link: ${paymentLink.url}
Webhook URL: http://localhost:${PORT}/webhook
Webhook Secret: ${WEBHOOK_SECRET}
Workbook: ${WORKBOOK_URL}
=========================================`);
      return;
    }

    if (request.method === 'GET' && request.url === '/status') {
      response.writeHead(200, { 'Content-Type': 'application/json' });
      response.end(JSON.stringify({
        status: 'running',
        port: PORT,
        paymentLink: paymentLink.url,
        workbookUrl: WORKBOOK_URL,
        webhookSecret: WEBHOOK_SECRET
      }));
      return;
    }

    response.writeHead(404, { 'Content-Type': 'text/plain' });
    response.end('Not Found');
  });

  server.listen(PORT, () => {
    console.log('\n=========================================');
    console.log('📦 LOCAL DELIVERY ENDPOINT STARTED');
    console.log('=========================================');
    console.log(`   Port: ${PORT}`);
    console.log(`   Test Payment Link: ${paymentLink.url}`);
    console.log(`   Webhook URL: http://localhost:${PORT}/webhook`);
    console.log(`   Workbook: ${WORKBOOK_URL}`);
    console.log('');
    console.log('=== SETUP COMPLETE ===');
    console.log('');
    console.log('To test:');
    console.log('  1. Buy the test payment link above');
    console.log('  2. Stripe webhook will forward to http://localhost:3000/webhook');
    console.log('  3. Email will be sent automatically');
    console.log('');
    console.log('Ensure Stripe CLI is forwarded to this endpoint:');
    console.log('  stripe listen --forward-to localhost:3000/webhook');
    console.log('');
  });
}

startServer().catch(console.error);
