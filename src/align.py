"""Выравнивает кадры рассвета по первому (ORB + гомография по нижней части кадра — город, холм)."""
import cv2, numpy as np, sys
def align(ref_p, mov_p, out_p):
    ref = cv2.imread(ref_p); mov = cv2.imread(mov_p)
    mov = cv2.resize(mov, (ref.shape[1], ref.shape[0]))
    g1 = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY); g2 = cv2.cvtColor(mov, cv2.COLOR_BGR2GRAY)
    g1 = cv2.createCLAHE(3.0, (8, 8)).apply(g1); g2 = cv2.createCLAHE(3.0, (8, 8)).apply(g2)
    mask = np.zeros_like(g1); mask[int(g1.shape[0]*.45):, :] = 255
    orb = cv2.ORB_create(6000)
    k1, d1 = orb.detectAndCompute(g1, mask); k2, d2 = orb.detectAndCompute(g2, mask)
    m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2)
    m = sorted(m, key=lambda x: x.distance)[:800]
    p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
    A, inl = cv2.estimateAffinePartial2D(p2, p1, method=cv2.RANSAC, ransacReprojThreshold=3)
    out = cv2.warpAffine(mov, A, (ref.shape[1], ref.shape[0]), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    cv2.imwrite(out_p, out)
    s = np.hypot(A[0,0], A[1,0]); print(out_p, 'scale %.4f tx %.1f ty %.1f inliers %d/%d' % (s, A[0,2], A[1,2], int(inl.sum()), len(m)))
for ref, mov, out in [a.split(':') for a in sys.argv[1:]]:
    align(ref, mov, out)
