# YoCode - Social Login Setup Guide (Google Workspace)

**Last Updated:** February 18, 2026
**Status:** Implementation Complete - Configuration Pending
**Google Workspace Account:** `admin@yocode.mx`

---

## Overview

YoCode supports social login with **Google** and **GitHub** using the `django-allauth` package. This guide is specifically written for setup using **Google Workspace** (formerly G Suite) with your `admin@yocode.mx` account.

### Features
- One-click login/registration with Google or GitHub
- Automatic account linking (if a user with the same email exists)
- Profile data population from social providers
- Redirect to checkout for new users, dashboard for paid users

### Why Google Workspace?
Since you have `admin@yocode.mx` on Google Workspace:
- Your OAuth app will be associated with your organization
- You can verify your domain ownership easily
- Professional branding with your domain
- Better trust signals for users

---

## Current Implementation Status

| Component | Status | Location |
|-----------|--------|----------|
| django-allauth | Installed | `requirements.txt` |
| URL Configuration | Complete | `yocode/urls.py` |
| Custom Adapters | Complete | `apps/accounts/adapters.py` |
| Login Template | Complete | `apps/accounts/templates/accounts/login.html` |
| Register Template | Complete | `apps/accounts/templates/accounts/register.html` |
| Settings | Complete | `yocode/settings.py` |
| **Google OAuth** | **PENDING** | Needs credentials in `.env` |
| **GitHub OAuth** | **PENDING** | Needs credentials in `.env` |

---

## Step 1: Set Up Google OAuth with Google Workspace

### 1.1 Access Google Cloud Console with Workspace Account

1. Open a new browser window (or incognito mode for clean session)
2. Go to [Google Cloud Console](https://console.cloud.google.com/)
3. **Sign in with your Google Workspace account**: `admin@yocode.mx`
4. If prompted, enter your Google Workspace password

> **Important**: Make sure you're logged in as `admin@yocode.mx`, not a personal Gmail account. Check the avatar in the top-right corner.

### 1.2 Create a New Google Cloud Project

1. Click the project dropdown at the top (next to "Google Cloud")
2. In the popup, click **New Project** (top-right)
3. Fill in the project details:
   - **Project name**: `YoCode Production`
   - **Organization**: Should show `yocode.mx` (your Workspace organization)
   - **Location**: Select your organization folder or leave as default
4. Click **Create**
5. Wait for the notification that the project was created
6. Click **Select Project** in the notification, or select it from the dropdown

### 1.3 Enable Required APIs

1. In the left sidebar, go to **APIs & Services** → **Library**
2. Search for and enable these APIs (click each, then click **Enable**):

| API | Purpose |
|-----|---------|
| **Google+ API** | Legacy API for user profile (may be deprecated) |
| **People API** | Modern API for user profile information |
| **Google Identity Services** | OAuth 2.0 authentication |

> **Note**: If you can't find "Google+ API", just enable "People API" - it's the modern replacement.

### 1.4 Configure OAuth Consent Screen

This is where you configure how your app appears to users when they authorize it.

1. Go to **APIs & Services** → **OAuth consent screen**
2. **User Type Selection**:

   | Option | Description | Choose If... |
   |--------|-------------|--------------|
   | **Internal** | Only users within `yocode.mx` organization | You only want Workspace users to login |
   | **External** | Any Google account can login | **SELECT THIS** - You want any user to sign up |

3. Click **Create**

4. **App Information** (Page 1):
   ```
   App name:                YoCode
   User support email:      admin@yocode.mx
   ```

5. **App Logo** (optional but recommended):
   - Click **Upload** and select your YoCode logo
   - Recommended size: 120x120 pixels, PNG format

6. **App Domain**:
   ```
   Application home page:       https://yocode.mx
   Application privacy policy:  https://yocode.mx/privacidad/
   Application terms of service: https://yocode.mx/terminos/
   ```

7. **Authorized domains**:
   - Click **Add Domain**
   - Enter: `yocode.mx`
   - Press Enter to confirm

8. **Developer contact information**:
   ```
   Email addresses:  admin@yocode.mx
   ```

9. Click **Save and Continue**

### 1.5 Configure Scopes

Scopes define what information your app can access from user accounts.

1. Click **Add or Remove Scopes**
2. In the filter box, search for and select these scopes:

| Scope | Description |
|-------|-------------|
| `.../auth/userinfo.email` | See user's email address |
| `.../auth/userinfo.profile` | See user's basic profile info (name, photo) |
| `openid` | Associate user with their Google account |

3. Click **Update**
4. You should see 3 scopes listed under "Your non-sensitive scopes"
5. Click **Save and Continue**

### 1.6 Test Users (Optional for External Apps)

Since you selected "External", this step is optional but useful for testing before publishing.

1. Click **Add Users**
2. Add test emails:
   ```
   admin@yocode.mx
   your-personal-email@gmail.com
   ```
3. Click **Add**
4. Click **Save and Continue**

### 1.7 Review and Go Back to Dashboard

1. Review your settings on the Summary page
2. Click **Back to Dashboard**

### 1.8 Publish the App (IMPORTANT for Production)

While in "Testing" mode, only test users can use Google login. For production:

1. On the OAuth consent screen page, find the **Publishing status** section
2. Click **Publish App**
3. Read the confirmation dialog
4. Click **Confirm**

> **Note**: For External apps, Google may require verification if you request sensitive scopes. The scopes we're using (email, profile, openid) are non-sensitive and typically don't require verification.

---

## Step 2: Create OAuth 2.0 Credentials

### 2.1 Create OAuth Client ID

1. Go to **APIs & Services** → **Credentials**
2. Click **+ Create Credentials** (top of page)
3. Select **OAuth client ID**

### 2.2 Configure the OAuth Client

1. **Application type**: Select **Web application**

2. **Name**: Enter `YoCode Web Client`

3. **Authorized JavaScript origins** - Click **Add URI** for each:
   ```
   https://yocode.mx
   https://www.yocode.mx
   ```

4. **Authorized redirect URIs** - Click **Add URI** for each:
   ```
   https://yocode.mx/cuentas/social/google/login/callback/
   https://www.yocode.mx/cuentas/social/google/login/callback/
   ```

   > **CRITICAL**: These URIs must match EXACTLY. No trailing spaces, correct protocol (https), correct path.

5. Click **Create**

### 2.3 Copy Your Credentials

A popup will appear with your credentials:

```
Client ID:     123456789012-abcdefghijklmnop.apps.googleusercontent.com
Client Secret: GOCSPX-AbCdEfGhIjKlMnOpQrStUvWxYz
```

**Copy both values and save them securely!**

You can also:
- Click the **Download JSON** button to save credentials
- Access them later from **APIs & Services** → **Credentials** → Click your OAuth client

---

## Step 3: Set Up GitHub OAuth

### 3.1 Create GitHub OAuth App

1. Go to [GitHub Developer Settings](https://github.com/settings/developers)
   - Or: GitHub → Settings → Developer settings → OAuth Apps
2. Click **New OAuth App**

### 3.2 Configure the OAuth App

Fill in the form:

| Field | Value |
|-------|-------|
| **Application name** | `YoCode` |
| **Homepage URL** | `https://yocode.mx` |
| **Application description** | `Aprende a programar con YoCode - Curso de Python` |
| **Authorization callback URL** | `https://yocode.mx/cuentas/social/github/login/callback/` |

> **CRITICAL**: The callback URL must be exact. Include the trailing slash!

3. Click **Register application**

### 3.3 Get Client ID and Generate Secret

1. After creating, you'll see your **Client ID** on the app page
2. Click **Generate a new client secret**
3. **Copy the Client Secret immediately** - it will only be shown once!

```
Client ID:     Ov23liAbCdEfGhIjKlMn
Client Secret: abc123def456ghi789jkl012mno345pqr678stu901
```

---

## Step 4: Configure PythonAnywhere

### 4.1 Connect to PythonAnywhere

1. Go to [PythonAnywhere](https://www.pythonanywhere.com)
2. Login with your `yocode` account
3. Open a **Bash console**

### 4.2 Edit Environment File

```bash
# Activate your virtual environment
workon yocode

# Navigate to project
cd ~/YoCodeV2

# Edit the .env file
nano .env
```

### 4.3 Add OAuth Credentials

Add these lines to your `.env` file:

```env
# =============================================================================
# GOOGLE OAUTH CREDENTIALS (Google Workspace: admin@yocode.mx)
# =============================================================================
GOOGLE_CLIENT_ID=123456789012-abcdefghijklmnop.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-AbCdEfGhIjKlMnOpQrStUvWxYz

# =============================================================================
# GITHUB OAUTH CREDENTIALS
# =============================================================================
GITHUB_CLIENT_ID=Ov23liAbCdEfGhIjKlMn
GITHUB_CLIENT_SECRET=abc123def456ghi789jkl012mno345pqr678stu901
```

Save the file:
- Press `Ctrl + O` to save
- Press `Enter` to confirm
- Press `Ctrl + X` to exit

### 4.4 Reload Web App

1. Go to PythonAnywhere **Web** tab
2. Click the green **Reload** button for `yocode.pythonanywhere.com`

---

## Step 5: Configure Django Sites Framework

### 5.1 Access Django Admin

1. Go to `https://yocode.mx/admin/` (or `https://yocode.pythonanywhere.com/admin/`)
2. Login with your superuser credentials

### 5.2 Update Site Configuration

1. In the admin sidebar, find **Sites** section
2. Click **Sites**
3. Click on the existing entry (probably `example.com`)
4. Update the fields:
   ```
   Domain name:  yocode.mx
   Display name: YoCode
   ```
5. Click **Save**

### 5.3 Verify SITE_ID

Your `settings.py` should have:

```python
SITE_ID = 1
```

This must match the ID of your site in Django Admin (check the URL when editing - it shows the ID).

---

## Step 6: Test Social Login

### 6.1 Test Google Login

1. Open an incognito/private browser window
2. Go to `https://yocode.mx/cuentas/iniciar-sesion/`
3. Click **"Continuar con Google"**
4. You should see Google's consent screen with:
   - App name: YoCode
   - Your logo (if uploaded)
   - Requesting: email, profile
5. Select your Google account or enter credentials
6. Click **Allow** or **Continue**
7. You should be redirected to:
   - `/pagos/checkout/` (new user or unpaid)
   - `/curso/dashboard/` (paid user)

### 6.2 Test GitHub Login

1. Open an incognito/private browser window
2. Go to `https://yocode.mx/cuentas/iniciar-sesion/`
3. Click **"Continuar con GitHub"**
4. You should see GitHub's authorization page
5. Click **Authorize YoCode**
6. Verify redirect works correctly

### 6.3 Test Account Linking

1. Create a regular account with email `test@gmail.com`
2. Logout
3. Use Google login with the same `test@gmail.com`
4. The accounts should be automatically linked (same user, not duplicate)

### 6.4 Verify User Data

After social login, check Django Admin:
1. Go to **Users** section
2. Find the newly created user
3. Verify:
   - Username was generated from email
   - Email is set correctly
   - First/Last name populated from social provider

---

## Troubleshooting

### Error: "Access blocked: This app's request is invalid"

**Cause**: Redirect URI mismatch

**Solution**:
1. Go to [Google Cloud Console](https://console.cloud.google.com/) → **APIs & Services** → **Credentials**
2. Click on your OAuth 2.0 Client ID
3. Check **Authorized redirect URIs** includes exactly:
   ```
   https://yocode.mx/cuentas/social/google/login/callback/
   ```
4. Common mistakes:
   - Missing trailing slash
   - Using `http://` instead of `https://`
   - Extra spaces
   - Wrong domain (www vs non-www)

### Error: "This app isn't verified"

**Cause**: App is still in testing mode or requires verification

**Solution**:
1. Go to **OAuth consent screen**
2. Click **Publish App**
3. For non-sensitive scopes, this should work immediately
4. If Google requires verification, you may need to submit for review

### Error: "redirect_uri_mismatch" (GitHub)

**Cause**: Callback URL doesn't match

**Solution**:
1. Go to [GitHub Developer Settings](https://github.com/settings/developers)
2. Click on your OAuth App
3. Verify **Authorization callback URL** is exactly:
   ```
   https://yocode.mx/cuentas/social/github/login/callback/
   ```

### Error: "SocialApp matching query does not exist"

**Cause**: Environment variables not loaded

**Solution**:
1. SSH into PythonAnywhere
2. Check `.env` has the credentials:
   ```bash
   cat ~/YoCodeV2/.env | grep GOOGLE
   cat ~/YoCodeV2/.env | grep GITHUB
   ```
3. Reload the web app
4. Check Django settings loads them:
   ```bash
   cd ~/YoCodeV2
   python manage.py shell
   >>> from django.conf import settings
   >>> print(settings.SOCIALACCOUNT_PROVIDERS['google']['APP']['client_id'])
   ```

### Error: 400 Bad Request / CSRF Error

**Cause**: Session or cookie issue

**Solution**:
1. Clear all cookies for yocode.mx
2. Try incognito mode
3. Verify `CSRF_TRUSTED_ORIGINS` in settings includes your domain:
   ```python
   CSRF_TRUSTED_ORIGINS = [
       'https://yocode.mx',
       'https://www.yocode.mx',
   ]
   ```

### Social Login Works But User Not Created

**Cause**: Auto-signup disabled or email not provided

**Solution**:
1. Check settings:
   ```python
   SOCIALACCOUNT_AUTO_SIGNUP = True
   SOCIALACCOUNT_EMAIL_REQUIRED = True
   ```
2. Verify the social provider returns email (some GitHub accounts have private emails)

---

## Technical Details

### OAuth Flow Diagram

```
User clicks "Continuar con Google"
         │
         ▼
Django redirects to Google OAuth
https://accounts.google.com/o/oauth2/v2/auth?
  client_id=YOUR_CLIENT_ID&
  redirect_uri=https://yocode.mx/cuentas/social/google/login/callback/&
  scope=email+profile+openid&
  response_type=code
         │
         ▼
User sees Google consent screen
(YoCode app requesting email, profile access)
         │
         ▼
User clicks "Allow"
         │
         ▼
Google redirects to callback URL with authorization code
https://yocode.mx/cuentas/social/google/login/callback/?code=AUTHORIZATION_CODE
         │
         ▼
django-allauth exchanges code for access token
         │
         ▼
django-allauth fetches user profile from Google
         │
         ▼
YoCodeSocialAccountAdapter.pre_social_login()
├── Checks if user with same email exists
└── Links social account if found
         │
         ▼
YoCodeSocialAccountAdapter.save_user()
├── Creates user if new
└── Populates name from Google profile
         │
         ▼
Redirect to:
├── /pagos/checkout/ (unpaid user)
└── /curso/dashboard/ (paid user)
```

### Key Files

| File | Purpose |
|------|---------|
| `yocode/settings.py` | OAuth provider configuration, SOCIALACCOUNT_PROVIDERS |
| `apps/accounts/adapters.py` | Custom social login behavior, redirects |
| `yocode/urls.py` | Social login URLs at `/cuentas/social/` |
| `templates/accounts/login.html` | Google/GitHub login buttons |
| `templates/accounts/register.html` | Google/GitHub register buttons |

### URL Structure

| URL | Purpose |
|-----|---------|
| `/cuentas/social/google/login/` | Initiate Google OAuth flow |
| `/cuentas/social/google/login/callback/` | Handle Google OAuth callback |
| `/cuentas/social/github/login/` | Initiate GitHub OAuth flow |
| `/cuentas/social/github/login/callback/` | Handle GitHub OAuth callback |

---

## Security Considerations

### Protect OAuth Secrets

- **NEVER** commit OAuth secrets to git
- Use environment variables (`.env` file)
- Ensure `.env` is in `.gitignore`
- Rotate secrets if compromised

### HTTPS Required

- OAuth requires HTTPS for all redirect URIs
- PythonAnywhere provides free Let's Encrypt certificates
- Ensure `SECURE_SSL_REDIRECT = True` in production

### Domain Verification (Google Workspace)

Since you're using Google Workspace with `yocode.mx`:
- Your domain is already verified with Google
- This adds trust to your OAuth app
- Users see your verified domain in the consent screen

### Monitor OAuth Activity

In Google Cloud Console:
1. Go to **APIs & Services** → **OAuth consent screen**
2. Click **View in Marketplace SDK** or check metrics
3. Monitor for unusual login patterns

---

## Checklist: Before Going Live

### Google OAuth (via Google Workspace)
- [ ] Logged into Google Cloud Console as `admin@yocode.mx`
- [ ] Created project under `yocode.mx` organization
- [ ] Enabled People API
- [ ] Configured OAuth consent screen
- [ ] Selected "External" user type
- [ ] Added `yocode.mx` as authorized domain
- [ ] Created OAuth 2.0 Client ID
- [ ] Added correct JavaScript origins
- [ ] Added correct redirect URIs (with trailing slash!)
- [ ] Copied Client ID and Secret to `.env`
- [ ] **Published the app** (moved out of Testing mode)

### GitHub OAuth
- [ ] Created OAuth App in GitHub Developer Settings
- [ ] Set correct homepage URL
- [ ] Set correct callback URL (with trailing slash!)
- [ ] Generated Client Secret
- [ ] Copied Client ID and Secret to `.env`

### PythonAnywhere
- [ ] Updated `.env` with all OAuth credentials
- [ ] Reloaded web app
- [ ] Django Sites configured with `yocode.mx`

### Testing
- [ ] Google login creates new user correctly
- [ ] Google login links to existing user with same email
- [ ] GitHub login creates new user correctly
- [ ] GitHub login links to existing user with same email
- [ ] Unpaid users redirect to checkout
- [ ] Paid users redirect to dashboard
- [ ] User profile populated (name from social provider)

---

## Quick Reference: Copy-Paste URLs

### Google OAuth - Authorized JavaScript Origins
```
https://yocode.mx
https://www.yocode.mx
```

### Google OAuth - Authorized Redirect URIs
```
https://yocode.mx/cuentas/social/google/login/callback/
https://www.yocode.mx/cuentas/social/google/login/callback/
```

### GitHub OAuth - Authorization Callback URL
```
https://yocode.mx/cuentas/social/github/login/callback/
```

---

## Support Resources

- **Google Cloud Console**: https://console.cloud.google.com/
- **Google Workspace Admin**: https://admin.google.com/
- **GitHub Developer Settings**: https://github.com/settings/developers
- **django-allauth Documentation**: https://docs.allauth.org/
- **Google OAuth 2.0 Documentation**: https://developers.google.com/identity/protocols/oauth2
- **GitHub OAuth Documentation**: https://docs.github.com/en/apps/oauth-apps/building-oauth-apps
- **PythonAnywhere Help**: https://help.pythonanywhere.com/

---

*Social Login Guide for Google Workspace - Last updated: February 18, 2026*
