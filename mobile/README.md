# Slipbridge app

Sign in, see your bets and totals. Uses the same account as the test page.

## Run on an Android phone from Windows
1. Install Node.js 24 LTS from https://nodejs.org and Git from https://git-scm.com.
2. On the phone, install Expo Go for SDK 58 from https://expo.dev/go.
3. In PowerShell:

        git clone https://github.com/ProtossScye/slipbridge.git
        cd slipbridge/mobile
        npm.cmd install
        npx.cmd expo start

4. Put the phone and laptop on the same Wi-Fi and scan the QR code with Expo Go.
   If it will not connect, stop with Ctrl+C and run `npx.cmd expo start --tunnel`.
