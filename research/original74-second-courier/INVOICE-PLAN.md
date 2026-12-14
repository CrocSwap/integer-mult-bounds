# Independent invoice verification

1. Parse the two native word objects and the shared caller. Compute binary frame ranks by XOR elimination, then derive paid MOVE counts and productive public rank increments for each word.
2. Expand one complete native invoice for each caller `J`. Require one invocation for every caller stage, apply the QUERY, IDLE and diagonal tariffs, and derive signed rank mass with zero empty-root credits.
3. Require the reconstructed original invoice to match the supplied reference. Use directed arithmetic to certify an opposite-sign crossing bracket for each invoice.
4. Record the verifier SHA-256 and invocation in `READY.json` for the coordinator to run.
