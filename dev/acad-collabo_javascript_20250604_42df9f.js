// University SSO Middleware
const shibboleth = require('passport-shibboleth');

app.use(passport.initialize());
passport.use(new shibboleth.Strategy({
  path: '/sso/callback',
  universityEntryPoint: process.env.SSO_ENTRY_POINT
}, (profile, done) => {
  User.findOrCreate({ eduId: profile.eduPersonPrincipalName }, done);
}));

// JWT Token Issuance
app.post('/auth/sso', passport.authenticate('shibboleth'), 
  (req, res) => {
    const token = jwt.sign(
      { userId: req.user.id, role: req.user.role },
      process.env.JWT_SECRET,
      { expiresIn: '2h' }
    );
    res.json({ token, onboarding: !req.user.profileComplete });
});