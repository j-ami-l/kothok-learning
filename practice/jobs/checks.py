def check_wait_seconds(m):
    assert [m.wait_seconds(n) for n in (1, 2, 3)] == [2, 4, 8]


def check_save_chunks(m):
    database = {"other": ["x"]}
    m.save_chunks(database, "s", ["a", "b"])
    m.save_chunks(database, "s", ["a", "b"])
    assert database == {"other": ["x"], "s": ["a", "b"]}, f"got {database}"


def check_run_job(m):
    def job_that(*errors):
        left = list(errors)

        def job():
            if left:
                raise left.pop(0)
        return job

    assert m.run_job(job_that()) == ("done", 1)
    assert m.run_job(job_that(m.TemporaryError(), m.TemporaryError())) == ("done", 3)
    assert m.run_job(job_that(*[m.TemporaryError() for _ in range(9)])) == ("failed", 3)
    assert m.run_job(job_that(m.PermanentError())) == ("failed", 1), "do not repeat a hopeless job"
