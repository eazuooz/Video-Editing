"""Read back the corrected 103 edition and compare it to all fourteen B49 intervals."""
import contrast103 as comparison
import verify103_terms as verifier
from series import reserve, read, sha


if __name__=='__main__':
    with reserve('compare-103-terms'):
        e = verifier.e
        e.configure()
        verifier.validate_encoded()
        review = read(e.qa/'preview-check.json')
        assert review['labels']==sha(e.qa/'label-diff.json') and review['inspection']==e.pins['priorInspection']
        comparison.compare(e.qa,e.dest,e.timeline,e.game)
