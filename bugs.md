# YoCode - Bug Fixes and Enhancements Log

0) I got the following error message when trying to do the first commit to github "$ git push -u origin main
Enumerating objects: 335, done.
Counting objects: 100% (335/335), done.
Delta compression using up to 16 threads
Compressing objects: 100% (321/321), done.
Writing objects: 100% (335/335), 3.79 MiB | 965.00 KiB/s, done.
Total 335 (delta 77), reused 0 (delta 0), pack-reused 0 (from 0)
remote: Resolving deltas: 100% (77/77), done.
remote: error: GH013: Repository rule violations found for refs/heads/main.
remote:
remote: - GITHUB PUSH PROTECTION
remote:   —————————————————————————————————————————
remote:     Resolve the following violations before pushing again
remote:
remote:     - Push cannot contain secrets
remote:
remote:
remote:      (?) Learn how to resolve a blocked push
remote:      https://docs.github.com/code-security/secret-scanning/working-with-secret-scanning-and-push-protection/working-with-push-protection-from-the-command-line#resolving-a-blocked-push
remote:
remote:
remote:       —— Stripe API Key ————————————————————————————————————
remote:        locations:
remote:          - commit: 8d30f75dac20a1f26ca92cc71493acb2c6d75968
remote:            path: stripe_settings.md:90
remote:          - commit: 8d30f75dac20a1f26ca92cc71493acb2c6d75968
remote:            path: stripe_settings.md:135
remote:
remote:        (?) To push, remove secret from commit(s) or follow this URL to allow the secret.
remote:        https://github.com/KrazikMaurel/EquinoxFinance/security/secret-scanning/unblock-secret/3EvFPbwi2X7kCINypy6oUUp9TH1
remote:
remote:
remote:       —— Stripe Test API Secret Key ————————————————————————
remote:        locations:
remote:          - commit: 8d30f75dac20a1f26ca92cc71493acb2c6d75968
remote:            path: PRD_YoCode.md:8483
remote:          - commit: 8d30f75dac20a1f26ca92cc71493acb2c6d75968
remote:            path: PRD_YoCodeV3.md:2613
remote:          - commit: 8d30f75dac20a1f26ca92cc71493acb2c6d75968
remote:            path: PRD_YoCode_v0.md:3755
remote:
remote:        (?) To push, remove secret from commit(s) or follow this URL to allow the secret.
remote:        https://github.com/KrazikMaurel/EquinoxFinance/security/secret-scanning/unblock-secret/3EvFPcVdgoT0piquHD3gLJ96rLT
remote:
remote:
remote:
To https://github.com/KrazikMaurel/EquinoxFinance.git
 ! [remote rejected] main -> main (push declined due to repository rule violations)
error: failed to push some refs to 'https://github.com/KrazikMaurel/EquinoxFinance.git'
" help me debug this project so that I can commit and push the project to github

1) Continue developing the complete equinoxfinance platform to have a production ready platform asap. Create a new analysis to check the pending features to be created and work on such list.