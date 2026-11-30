'use strict';
const { execSync } = require('child_process');
const path = '/home/destiny/video_env/bin/python3';
const queryVault = '/home/destiny/ozark_prepper/read_vault_key.py';
const env = {
  ...process.env,
  PYTHONPATH: '/home/destiny/.hermes/cache/scratch/hermes_kernel_y1j4smhv:/home/destiny/.hermes/hermes-agent:/home/destiny/video_env/lib/python3.12/site-packages'
};

// Read key from vault
const vaultKey = execSync(\`\"${path}\" \"${queryVault}\"\`, { encoding: 'utf8', env });
const key = vaultKey.trim();
console.log('Key read from vault: ' + key.substring(0, 12) + '...');

// Set the key and test Stripe API
process.env.STRIPE_SECRET_KEY = key;
const stripe = require('stripe')(key);

async function testStripe() {
  try {
    const account = await stripe.accounts.retrieve('acct_1JWzc81V3Z3S9K1l');
    console.log('Stripe API access: SUCCESS');
    console.log('Account ID:', account.id);
    console.log('Account Currency:', account.currency);
  } catch (error) {
    console.error('Stripe API error:');
    console.error('Message:', error.message);
    console.error('Type:', error.type);
    process.exit(1);
  }
}

testStripe();
