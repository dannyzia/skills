yaml


name: code-security
description: Review code for security vulnerabilities and implement secure coding practices. Use when users ask to check for security issues, review authentication, or identify vulnerabilities in code.
Code Security Review
Overview
Review code for security vulnerabilities, implement secure authentication, and follow security best practices.

When to Use
Review code for vulnerabilities
Implement secure authentication
Check for OWASP Top 10 issues
Secure API endpoints
Handle sensitive data
Implement encryption
Common Vulnerabilities
SQL Injection
javascript


// VULNERABLE
const query = `SELECT * FROM users WHERE id = ${userId}`;
// SECURE - Use parameterized queries
const result = await db.query(
    'SELECT * FROM users WHERE id = $1',
    [userId]
);
Cross-Site Scripting (XSS)
javascript


// VULNERABLE - Direct HTML insertion
element.innerHTML = userInput;
// SECURE - Escape or use text content
element.textContent = userInput;
// Or sanitize HTML
import DOMPurify from 'dompurify';
element.innerHTML = DOMPurify.sanitize(userInput);
Command Injection
javascript


// VULNERABLE
const cmd = `ls ${userInput}`;
exec(cmd);
// SECURE - Avoid shell commands, use Node APIs
const fs = require('fs');
const files = fs.readdirSync(userPath);
Path Traversal
javascript


// VULNERABLE
app.get('/files/:filename', (req, res) => {
    res.sendFile(__dirname + '/uploads/' + req.params.filename);
});
// SECURE - Validate and sanitize path
app.get('/files/:filename', (req, res) => {
    const filename = path.basename(req.params.filename);
    const safePath = path.join(__dirname, 'uploads', filename);
    res.sendFile(safePath);
});
Authentication
Password Hashing
javascript


import bcrypt from 'bcrypt';
async function hashPassword(password) {
    const salt = await bcrypt.genSalt(12);
    return bcrypt.hash(password, salt);
}
async function verifyPassword(password, hash) {
    return bcrypt.compare(password, hash);
}
JWT Security
javascript


import jwt from 'jsonwebtoken';
// Sign token with expiration
const token = jwt.sign(
    { userId: user.id, role: user.role },
    process.env.JWT_SECRET,
    { expiresIn: '1h' }
);
// Verify and decode
try {
    const decoded = jwt.verify(token, process.env.JWT_SECRET);
} catch (err) {
    // Handle invalid/expired token
}
Session Security
javascript


// Use secure cookies
app.use(session({
    secret: process.env.SESSION_SECRET,
    resave: false,
    saveUninitialized: false,
    cookie: {
        secure: true,        // HTTPS only
        httpOnly: true,       // No JS access
        sameSite: 'strict',   // CSRF protection
        maxAge: 3600000       // 1 hour
    }
}));
Input Validation
Use Joi/Zod
javascript


import Joi from 'joi';
const userSchema = Joi.object({
    email: Joi.string().email().required(),
    password: Joi.string().min(8).pattern(/^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/).required(),
    age: Joi.number().integer().min(13).max(120).optional()
});
const { error, value } = userSchema.validate(req.body);
if (error) {
    return res.status(400).json({ error: error.details[0].message });
}
Sanitize Input
javascript


import validator from 'validator';
const cleanInput = {
    email: validator.normalizeEmail(userInput.email),
    text: validator.escape(userInput.text),
    url: validator.isURL(userInput.url, { require_protocol: true })
};
API Security
Rate Limiting
javascript


import rateLimit from 'express-rate-limit';
const limiter = rateLimit({
    windowMs: 15 * 60 * 1000, // 15 minutes
    max: 100,                 // Limit per IP
    message: 'Too many requests'
});
app.use('/api', limiter);
// Stricter for auth
app.use('/api/auth', rateLimit({
    windowMs: 60 * 60 * 1000,
    max: 5                     // 5 attempts per hour
}));
CORS
javascript


app.use(cors({
    origin: process.env.ALLOWED_ORIGINS?.split(','),
    credentials: true,
    methods: ['GET', 'POST', 'PUT', 'DELETE'],
    allowedHeaders: ['Content-Type', 'Authorization']
}));
Security Headers
javascript


import helmet from 'helmet';
app.use(helmet());  // Adds security headers
// Content Security Policy
app.use(helmet.contentSecurityPolicy({
    directives: {
        defaultSrc: ["'self'"],
        scriptSrc: ["'self'", "'trusted-cdn.com'"],
        styleSrc: ["'self'", "'unsafe-inline'"]
    }
}));
Secrets Management
Never Hardcode Secrets
javascript


// BAD
const apiKey = 'sk_live_123456789';
// GOOD - Environment variables
const apiKey = process.env.API_KEY;
// GOOD - Secrets manager
import { getSecret } from './secrets-manager';
const apiKey = await getSecret('api_key');
.env Example
env


# Database
DATABASE_URL=postgresql://user:password@localhost:5432/db
# Secrets
JWT_SECRET=your-super-secret-jwt-key
SESSION_SECRET=another-secure-secret
API_KEY=your-api-key
# External services
STRIPE_SECRET=sk_live_xxxxx
SENDGRID_API_KEY=SG.xxxxx
Data Protection
Encrypt Sensitive Data
javascript


import crypto from 'crypto';
const algorithm = 'aes-256-gcm';
const key = Buffer.from(process.env.ENCRYPTION_KEY, 'hex');
function encrypt(text) {
    const iv = crypto.randomBytes(16);
    const cipher = crypto.createCipheriv(algorithm, key, iv);
    let encrypted = cipher.update(text, 'utf8', 'hex');
    encrypted += cipher.final('hex');
    const authTag = cipher.getAuthTag().toString('hex');
    return { iv: iv.toString('hex'), encrypted, authTag };
}
function decrypt(encryptedData) {
    const decipher = crypto.createDecipheriv(
        algorithm,
        key,
        Buffer.from(encryptedData.iv, 'hex')
    );
    decipher.setAuthTag(Buffer.from(encryptedData.authTag, 'hex'));
    let decrypted = decipher.update(encryptedData.encrypted, 'hex', 'utf8');
    decrypted += decipher.final('utf8');
    return decrypted;
}
Security Checklist
Input validation on all endpoints
Parameterized queries for database
Password hashing with bcrypt
JWT with expiration
Rate limiting
HTTPS everywhere
Secure cookies
Security headers
Secrets in env vars
Encrypt sensitive data
Log security events
Regular dependency updates
