# Check Lists - LogLens Project

## Testing Models

### Positive Tests

#### **LogEntry**

- [ ] Create with valid parameters => Object created successfully
- [ ] Level in lowercase => Converted to uppercase automatically
- [ ] Spaces around values => Trimmed properly

#### **ParseError**

- [ ] Create with valid parameters => Object created successfully
- [ ] Raw line ends with `\r` => Carriage return removed
- [ ] Raw line ends with `\r\n` => Both characters removed
- [ ] Spaces around reason => Trimmed properly
- [ ] Minimum line_number (1) + valid parameters => Object created successfully

#### **LogSummary**

- [ ] Create with valid parameters => Object created successfully
- [ ] All counters are zero => Object created successfully
- [ ] first_event equals last_event => Object created successfully
- [ ] Both events are None => Object created successfully
- [ ] Empty levels dict => Object created successfully
- [ ] Empty modules dict => Object created successfully
- [ ] Broken lines with elements matching count => Object created successfully

---

### Negative Tests

#### **LogEntry Type Validation**

- [ ] timestamp is not datetime => TypeError raised
- [ ] level is not string => TypeError raised
- [ ] module is not string => TypeError raised
- [ ] message is not string => TypeError raised
- [ ] level is not in allowed values => ValidationError raised

#### **LogEntry Value Validation**

- [ ] level is empty/spaces only => ValidationError raised
- [ ] module is empty/spaces only => ValidationError raised
- [ ] message is empty/spaces only => ValidationError raised

#### **ParseError Type Validation**

- [ ] raw_line is not string => TypeError raised
- [ ] reason is not string => TypeError raised

#### **ParseError Value Validation**

- [ ] reason is empty/spaces only => ValidationError raised
- [ ] line_number less than 1 => ValidationError raised

#### **LogSummary Type Validation**

- [ ] input_file is not Path => TypeError raised
- [ ] total_lines is not integer => TypeError raised
- [ ] valid_lines_count is not integer => TypeError raised
- [ ] broken_lines_count is not integer => TypeError raised
- [ ] levels is not dict => TypeError raised
- [ ] modules is not dict => TypeError raised
- [ ] first_event is not datetime/None => TypeError raised
- [ ] last_event is not datetime/None => TypeError raised
- [ ] broken_lines is not list => TypeError raised

#### **LogSummary Value Validation**

- [ ] total_lines < 0 => ValidationError raised
- [ ] valid_lines_count < 0 => ValidationError raised
- [ ] broken_lines_count < 0 => ValidationError raised
- [ ] valid_lines_count + broken_lines_count ≠ total_lines => ValidationError raised
- [ ] levels contains non-int value => ValidationError raised
- [ ] levels contains negative value => ValidationError raised
- [ ] modules contains non-int value => ValidationError raised
- [ ] modules contains negative value => ValidationError raised
- [ ] first_event > last_event (both not None) => ValidationError raised
- [ ] broken_lines length ≠ broken_lines_count => ValidationError raised
- [ ] broken_lines contains non-ParseError object => ValidationError raised
