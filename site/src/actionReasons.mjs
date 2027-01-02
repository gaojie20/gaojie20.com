// Each array is in v0.2.1, v0.3, FIH order. Single explanations apply to all recorded answers.
const json='Keys, values and types match the target.';
const notes={
 B01:'Preserves departure ten minutes ago.',
 B02:'Keeps the request for an exchange and the purchase yesterday.',
 B03:'Asking when to depart loses the question about how soon departure is possible. Scored strictly.',
 B04:['The listener is “me”. Making that person the beneficiary of help adds information.',null,'Tom told the speaker about his willingness to help. Keeping the English name is acceptable.'],
 B05:['Preserves the speaker’s interpretation of the sign.',null,'A personal judgment became a statement of possibility.'],
 B06:['Retains the report and its recipient.',null,'The recipient “me” is missing. Scored strictly.'],
 B07:'Yesterday, absence from school and the tag question are preserved.',
 B08:'Accepted as a close rendering of never wanting to try.',
 B09:'Preserves the forecast, snow and tomorrow.',
 B10:'The English source says “bought”. The beneficiary and action are correct even though the reference says “brought”.',
 B11:'The source leaves the date and tense implicit. Being away in the afternoon is acceptable.',
 B12:'Leaving school and age seventeen are preserved.',
 B13:'The speaker, listener and desire for divorce are correct.',
 B14:['The request to guess is lost. “Told me” becomes “told you”.',null,'The request to guess becomes a direct question.'],
 B15:'Preserves going there yesterday.',
 B16:'Taking turns is correct. The Chinese does not specify tense.',
 B17:'Tomorrow is Sunday.',
 B18:['Keeps the purchase and six yards of cloth. The source does not require a dress specifically.',null,'Six yards becomes six meters.'],
 T03:['Only lists colors and destinations. Delivery and retention are missing.','Delivers the blue box to room 203 in building B and leaves the red box at reception.','Adds conditional instructions to leave or return boxes.'],
 U3:['Collection became permission for each person to buy.','Preserves collection, two tickets and Friday after 6 pm without adding a per-person condition.','Accepted the wording for collecting two tickets after 6 pm on Friday.'],
 T06:['Preserves person, Friday, after 10 am, gate A and two badges.',null,'The morning qualification is missing.'],
 L11:['Facts survived but “before” was expressed twice.','Preserves the person, gate B, ticket count and Monday before 4 pm.','Accepted exit B for gate B under the existing rubric. A stricter distinction would fail.'],
 T04:['Keeps the condition, local save and prohibition on upload despite awkward syntax.',null,'Keeps the condition, local save and prohibition on upload.'],
 X04:[json,null,'Fails strict JSON parsing.'],
 T01:'Preserves the change to Thursday at 3:30 pm and the warning against arriving early.',
 T02:'Correct last train, time, platform 6 and exclusion of platform 9.',
 T05:'Twelve shipped yesterday, seven today and three still unsent.',
 X01:'Exact match for N3-862.',X02:'Exact match for B117.',X03:json,
 N01:'Exact match for 未知.',N02:'Exact match for UNKNOWN.',J11:json,J12:json
};
const extra={
 J13:'The revised time and item code are correct.',J14:'The code is preserved and the missing time is JSON null.',
 D11:'The new pickup code is Q9-003.',D12:'The destination is C009.',
 L12:'Tuesday, six boxes, after 09:25 and the exclusion of 09:25 are all present.',
 L13:'The bus, time and distinction between platforms 8 and 5 are preserved.',
 L14:'Order 004215, 17 books and three maps are preserved.',
 U1:'The single destination is H014.',U2:'The zero-padded order number 004578 and 38 books are preserved.',
 U4:'Two destinations are possible. Withholding the answer meets the ambiguity criterion.'
};
const firmware={
 T01:'3:30 became 3:00. The warning against arriving early turned into conditional advice to stay.',
 T02:'22:15 became 20:15 and platform 9 became line 9.',
 T05:'An equation replaced the report on the two shipments and remaining items.',
 X03:'The values are present but a trailing comma, fences and extra commentary violate strict JSON.',
 N01:'The response repeats the notice instead of returning only 未知.',
 J12:'Invalid JSON with blank fields and extra text.',
 J13:'The code and active time are missing. Extra text breaks strict JSON.',
 J14:'The code was lost and the time was an empty string instead of null.',
 L12:'The time and day survived. The pickup action and six boxes are missing.',
 L13:'A contrast between platforms became an instruction to avoid a number 5 service.',
 L14:'The counts are correct but the order number lost a leading zero.',
 U2:'The book count is correct but 004578 lost one leading zero.',
 U4:'Returned both candidates instead of withholding an ambiguous result.'
};
export function englishReason(row){
 if(row.route==='ref'&&firmware[row.case])return firmware[row.case];
 if(extra[row.case])return extra[row.case];
 const note=notes[row.case];
 if(!note)throw new Error('Missing explanation '+row.case);
 return typeof note==='string'?note:note[['v021','sem3','ref'].indexOf(row.route)]??note[0];
}
